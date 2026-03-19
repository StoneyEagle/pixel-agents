import * as fs from 'fs';
import * as path from 'path';
import * as vscode from 'vscode';
import type { AgentState } from './types.js';
import { cancelWaitingTimer, cancelPermissionTimer, clearAgentActivity } from './timerManager.js';
import { processTranscriptLine } from './transcriptParser.js';
import type { AchievementHooks } from './transcriptParser.js';

let globalAchievementHooks: AchievementHooks | undefined;

export function setAchievementHooks(hooks: AchievementHooks): void {
	globalAchievementHooks = hooks;
}
import { FILE_WATCHER_POLL_INTERVAL_MS, PROJECT_SCAN_INTERVAL_MS } from './constants.js';

/** How recently (ms) a JSONL file must have been modified to count as an active session on startup. */
const ACTIVE_SESSION_WINDOW_MS = 60_000;

/** How long (ms) a detached agent's JSONL can go unmodified before it is considered stale. */
const STALE_DETACHED_SESSION_MS = 5 * 60_000;

export function startFileWatching(
	agentId: number,
	filePath: string,
	agents: Map<number, AgentState>,
	fileWatchers: Map<number, fs.FSWatcher>,
	pollingTimers: Map<number, ReturnType<typeof setInterval>>,
	waitingTimers: Map<number, ReturnType<typeof setTimeout>>,
	permissionTimers: Map<number, ReturnType<typeof setTimeout>>,
	webview: vscode.Webview | undefined,
): void {
	// Primary: fs.watch
	try {
		const watcher = fs.watch(filePath, () => {
			readNewLines(agentId, agents, waitingTimers, permissionTimers, webview);
		});
		fileWatchers.set(agentId, watcher);
	} catch (e) {
		console.log(`[Pixel Agents] fs.watch failed for agent ${agentId}: ${e}`);
	}

	// Backup: poll every 2s
	const interval = setInterval(() => {
		if (!agents.has(agentId)) { clearInterval(interval); return; }
		readNewLines(agentId, agents, waitingTimers, permissionTimers, webview);
	}, FILE_WATCHER_POLL_INTERVAL_MS);
	pollingTimers.set(agentId, interval);
}

export function readNewLines(
	agentId: number,
	agents: Map<number, AgentState>,
	waitingTimers: Map<number, ReturnType<typeof setTimeout>>,
	permissionTimers: Map<number, ReturnType<typeof setTimeout>>,
	webview: vscode.Webview | undefined,
): void {
	const agent = agents.get(agentId);
	if (!agent) {return;}
	try {
		const stat = fs.statSync(agent.jsonlFile);
		if (stat.size <= agent.fileOffset) {return;}

		const buf = Buffer.alloc(stat.size - agent.fileOffset);
		const fd = fs.openSync(agent.jsonlFile, 'r');
		fs.readSync(fd, buf, 0, buf.length, agent.fileOffset);
		fs.closeSync(fd);
		agent.fileOffset = stat.size;

		const text = agent.lineBuffer + buf.toString('utf-8');
		const lines = text.split('\n');
		agent.lineBuffer = lines.pop() || '';

		const hasLines = lines.some(l => l.trim());
		if (hasLines) {
			// New data arriving — cancel permission timer (data flowing means tool is not stuck)
			// NOTE: waiting timer is NOT cancelled here — processTranscriptLine handles it
			// on assistant/user records to avoid resetting text-only turn detection
			cancelPermissionTimer(agentId, permissionTimers);
			if (agent.permissionSent) {
				agent.permissionSent = false;
				webview?.postMessage({ type: 'agentToolPermissionClear', id: agentId });
			}
		}

		for (const line of lines) {
			if (!line.trim()) {continue;}
			processTranscriptLine(agentId, line, agents, waitingTimers, permissionTimers, webview, globalAchievementHooks);
		}
	} catch (e) {
		console.log(`[Pixel Agents] Read error for agent ${agentId}: ${e}`);
	}
}

export function ensureProjectScan(
	projectDir: string,
	knownJsonlFiles: Set<string>,
	projectScanTimerRef: { current: ReturnType<typeof setInterval> | null },
	activeAgentIdRef: { current: number | null },
	nextAgentIdRef: { current: number },
	agents: Map<number, AgentState>,
	fileWatchers: Map<number, fs.FSWatcher>,
	pollingTimers: Map<number, ReturnType<typeof setInterval>>,
	waitingTimers: Map<number, ReturnType<typeof setTimeout>>,
	permissionTimers: Map<number, ReturnType<typeof setTimeout>>,
	webview: vscode.Webview | undefined,
	persistAgents: () => void,
): void {
	if (projectScanTimerRef.current) {return;}

	// On first scan: detect any JSONL files that are actively being written to and
	// create detached agents for them so externally-launched Claude Code sessions
	// appear in the panel immediately.
	detectActiveSessions(
		projectDir, knownJsonlFiles, nextAgentIdRef, agents,
		fileWatchers, pollingTimers, waitingTimers, permissionTimers,
		webview, persistAgents,
	);

	projectScanTimerRef.current = setInterval(() => {
		scanForNewJsonlFiles(
			projectDir, knownJsonlFiles, activeAgentIdRef, nextAgentIdRef,
			agents, fileWatchers, pollingTimers, waitingTimers, permissionTimers,
			webview, persistAgents,
		);
		pruneStaleDetachedAgents(
			agents, fileWatchers, pollingTimers, waitingTimers, permissionTimers,
			webview, persistAgents,
		);
	}, PROJECT_SCAN_INTERVAL_MS);
}

/**
 * Called once on startup. Reads all existing JSONL files in the project directory;
 * any that were modified within the last 60 seconds and are not already tracked
 * by an agent are treated as active external Claude Code sessions and get a
 * detached agent (no terminal reference).
 */
function detectActiveSessions(
	projectDir: string,
	knownJsonlFiles: Set<string>,
	nextAgentIdRef: { current: number },
	agents: Map<number, AgentState>,
	fileWatchers: Map<number, fs.FSWatcher>,
	pollingTimers: Map<number, ReturnType<typeof setInterval>>,
	waitingTimers: Map<number, ReturnType<typeof setTimeout>>,
	permissionTimers: Map<number, ReturnType<typeof setTimeout>>,
	webview: vscode.Webview | undefined,
	persistAgents: () => void,
): void {
	let files: string[];
	try {
		files = fs.readdirSync(projectDir)
			.filter(f => f.endsWith('.jsonl'))
			.map(f => path.join(projectDir, f));
	} catch { return; }

	const now = Date.now();
	const existingJsonlFiles = new Set<string>();
	for (const agent of agents.values()) {
		existingJsonlFiles.add(agent.jsonlFile);
	}

	for (const file of files) {
		// Already tracked — just mark known so periodic scan doesn't re-process it
		knownJsonlFiles.add(file);
		if (existingJsonlFiles.has(file)) {continue;}

		// Check modification time
		let mtime: number;
		try {
			mtime = fs.statSync(file).mtimeMs;
		} catch { continue; }

		if (now - mtime > ACTIVE_SESSION_WINDOW_MS) {
			// File is older than the active-session window — skip on startup
			continue;
		}

		// Active session detected — try to match to an existing Claude terminal first
		const matchedTerminal = findClaudeTerminal(file);
		createDetachedAgent(
			file, projectDir, matchedTerminal,
			nextAgentIdRef, agents,
			fileWatchers, pollingTimers, waitingTimers, permissionTimers,
			webview, persistAgents,
		);
	}
}

/**
 * Attempt to find a VS Code terminal that is plausibly running Claude Code
 * for the given JSONL file.  We match by checking if any terminal name contains
 * "claude" (case-insensitive) and if the session UUID from the filename appears
 * in the terminal's name.  Falls back to any Claude-named terminal if no exact
 * match is possible.
 */
function findClaudeTerminal(jsonlFile: string): vscode.Terminal | null {
	const sessionId = path.basename(jsonlFile, '.jsonl');
	const claudeTerminals = vscode.window.terminals.filter(
		t => t.name.toLowerCase().includes('claude'),
	);

	if (claudeTerminals.length === 0) {return null;}

	// Prefer an exact session-ID match in the terminal name
	const exact = claudeTerminals.find(t => t.name.includes(sessionId));
	if (exact) {return exact;}

	// Return the first Claude terminal as a best-effort match
	return claudeTerminals[0];
}

/**
 * Extract an agent name from the first few lines of a JSONL file.
 * Looks for a `slug` field on the first assistant message, then falls back
 * to the session UUID derived from the filename.
 */
function extractAgentName(jsonlFile: string): string {
	const sessionId = path.basename(jsonlFile, '.jsonl');
	try {
		const content = fs.readFileSync(jsonlFile, 'utf-8');
		const lines = content.split('\n');
		for (const line of lines) {
			if (!line.trim()) {continue;}
			try {
				const record = JSON.parse(line);
				if (record.type === 'assistant') {
					// Claude Code embeds a slug in some transcript formats
					if (typeof record.slug === 'string' && record.slug) {
						return record.slug;
					}
					// Some versions put it at top level
					if (typeof record.sessionId === 'string' && record.sessionId) {
						return record.sessionId.slice(0, 8);
					}
				}
			} catch { /* malformed line — skip */ }
		}
	} catch { /* unreadable */ }

	// Fall back to a short form of the session UUID
	return sessionId.slice(0, 8);
}

/**
 * Create a detached agent (no terminal, or with a best-effort terminal match)
 * for an externally-detected JSONL session file.
 */
function createDetachedAgent(
	jsonlFile: string,
	projectDir: string,
	terminalRef: vscode.Terminal | null,
	nextAgentIdRef: { current: number },
	agents: Map<number, AgentState>,
	fileWatchers: Map<number, fs.FSWatcher>,
	pollingTimers: Map<number, ReturnType<typeof setInterval>>,
	waitingTimers: Map<number, ReturnType<typeof setTimeout>>,
	permissionTimers: Map<number, ReturnType<typeof setTimeout>>,
	webview: vscode.Webview | undefined,
	persistAgents: () => void,
): void {
	const id = nextAgentIdRef.current++;
	const name = extractAgentName(jsonlFile);

	const agent: AgentState = {
		id,
		name,
		terminalRef,
		projectDir,
		jsonlFile,
		fileOffset: 0,
		lineBuffer: '',
		activeToolIds: new Set(),
		activeToolStatuses: new Map(),
		activeToolNames: new Map(),
		activeSubagentToolIds: new Map(),
		activeSubagentToolNames: new Map(),
		earlyCompletionToolIds: new Set(),
		isWaiting: false,
		permissionSent: false,
		hadToolsInTurn: false,
		usage: { inputTokens: 0, outputTokens: 0, cacheCreationTokens: 0, cacheReadTokens: 0, model: null },
		lastToolStartTime: 0,
		recentToolStarts: [],
		errorCountInTurn: 0,
	};

	agents.set(id, agent);
	persistAgents();

	console.log(`[Pixel Agents] Agent ${id} (${name}): auto-detected detached session ${path.basename(jsonlFile)}${terminalRef ? ` → terminal "${terminalRef.name}"` : ''}`);
	webview?.postMessage({ type: 'agentCreated', id, name });

	startFileWatching(id, jsonlFile, agents, fileWatchers, pollingTimers, waitingTimers, permissionTimers, webview);
	readNewLines(id, agents, waitingTimers, permissionTimers, webview);
}

/**
 * Remove detached agents whose JSONL file has not been modified for more than
 * STALE_DETACHED_SESSION_MS.  This keeps the panel clean after external Claude
 * Code processes finish.
 */
function pruneStaleDetachedAgents(
	agents: Map<number, AgentState>,
	fileWatchers: Map<number, fs.FSWatcher>,
	pollingTimers: Map<number, ReturnType<typeof setInterval>>,
	waitingTimers: Map<number, ReturnType<typeof setTimeout>>,
	permissionTimers: Map<number, ReturnType<typeof setTimeout>>,
	webview: vscode.Webview | undefined,
	persistAgents: () => void,
): void {
	const now = Date.now();
	for (const [id, agent] of agents) {
		// Only prune detached agents (no terminal reference)
		if (agent.terminalRef !== null) {continue;}

		let mtime: number;
		try {
			mtime = fs.statSync(agent.jsonlFile).mtimeMs;
		} catch {
			// File gone — remove immediately
			mtime = 0;
		}

		if (now - mtime > STALE_DETACHED_SESSION_MS) {
			console.log(`[Pixel Agents] Agent ${id} (${agent.name}): stale detached session — removing`);

			// Stop file watching
			fileWatchers.get(id)?.close();
			fileWatchers.delete(id);
			const pt = pollingTimers.get(id);
			if (pt) {clearInterval(pt);}
			pollingTimers.delete(id);

			cancelWaitingTimer(id, waitingTimers);
			cancelPermissionTimer(id, permissionTimers);

			agents.delete(id);
			webview?.postMessage({ type: 'agentClosed', id });
		}
	}
	persistAgents();
}

function scanForNewJsonlFiles(
	projectDir: string,
	knownJsonlFiles: Set<string>,
	activeAgentIdRef: { current: number | null },
	nextAgentIdRef: { current: number },
	agents: Map<number, AgentState>,
	fileWatchers: Map<number, fs.FSWatcher>,
	pollingTimers: Map<number, ReturnType<typeof setInterval>>,
	waitingTimers: Map<number, ReturnType<typeof setTimeout>>,
	permissionTimers: Map<number, ReturnType<typeof setTimeout>>,
	webview: vscode.Webview | undefined,
	persistAgents: () => void,
): void {
	let files: string[];
	try {
		files = fs.readdirSync(projectDir)
			.filter(f => f.endsWith('.jsonl'))
			.map(f => path.join(projectDir, f));
	} catch { return; }

	for (const file of files) {
		if (!knownJsonlFiles.has(file)) {
			knownJsonlFiles.add(file);
			if (activeAgentIdRef.current !== null) {
				// Active agent focused → /clear reassignment
				console.log(`[Pixel Agents] New JSONL detected: ${path.basename(file)}, reassigning to agent ${activeAgentIdRef.current}`);
				reassignAgentToFile(
					activeAgentIdRef.current, file,
					agents, fileWatchers, pollingTimers, waitingTimers, permissionTimers,
					webview, persistAgents,
				);
			} else {
				// No active agent → try to adopt the focused terminal
				const activeTerminal = vscode.window.activeTerminal;
				if (activeTerminal) {
					let owned = false;
					for (const agent of agents.values()) {
						if (agent.terminalRef === activeTerminal) {
							owned = true;
							break;
						}
					}
					if (!owned) {
						adoptTerminalForFile(
							activeTerminal, file, projectDir,
							nextAgentIdRef, agents, activeAgentIdRef,
							fileWatchers, pollingTimers, waitingTimers, permissionTimers,
							webview, persistAgents,
						);
					}
				} else {
					// No focused terminal — create a detached agent so externally-launched
					// Claude Code sessions are still tracked and shown in the panel.
					const matchedTerminal = findClaudeTerminal(file);
					createDetachedAgent(
						file, projectDir, matchedTerminal,
						nextAgentIdRef, agents,
						fileWatchers, pollingTimers, waitingTimers, permissionTimers,
						webview, persistAgents,
					);
				}
			}
		}
	}
}

function adoptTerminalForFile(
	terminal: vscode.Terminal,
	jsonlFile: string,
	projectDir: string,
	nextAgentIdRef: { current: number },
	agents: Map<number, AgentState>,
	activeAgentIdRef: { current: number | null },
	fileWatchers: Map<number, fs.FSWatcher>,
	pollingTimers: Map<number, ReturnType<typeof setInterval>>,
	waitingTimers: Map<number, ReturnType<typeof setTimeout>>,
	permissionTimers: Map<number, ReturnType<typeof setTimeout>>,
	webview: vscode.Webview | undefined,
	persistAgents: () => void,
): void {
	const id = nextAgentIdRef.current++;
	const name = terminal.name || `Agent ${id}`;
	const agent: AgentState = {
		id,
		name,
		terminalRef: terminal,
		projectDir,
		jsonlFile,
		fileOffset: 0,
		lineBuffer: '',
		activeToolIds: new Set(),
		activeToolStatuses: new Map(),
		activeToolNames: new Map(),
		activeSubagentToolIds: new Map(),
		activeSubagentToolNames: new Map(),
		earlyCompletionToolIds: new Set(),
		isWaiting: false,
		permissionSent: false,
		hadToolsInTurn: false,
		usage: { inputTokens: 0, outputTokens: 0, cacheCreationTokens: 0, cacheReadTokens: 0, model: null },
		lastToolStartTime: 0,
		recentToolStarts: [],
		errorCountInTurn: 0,
	};

	agents.set(id, agent);
	activeAgentIdRef.current = id;
	persistAgents();

	console.log(`[Pixel Agents] Agent ${id} (${name}): adopted terminal "${terminal.name}" for ${path.basename(jsonlFile)}`);
	webview?.postMessage({ type: 'agentCreated', id, name });

	startFileWatching(id, jsonlFile, agents, fileWatchers, pollingTimers, waitingTimers, permissionTimers, webview);
	readNewLines(id, agents, waitingTimers, permissionTimers, webview);
}

export function reassignAgentToFile(
	agentId: number,
	newFilePath: string,
	agents: Map<number, AgentState>,
	fileWatchers: Map<number, fs.FSWatcher>,
	pollingTimers: Map<number, ReturnType<typeof setInterval>>,
	waitingTimers: Map<number, ReturnType<typeof setTimeout>>,
	permissionTimers: Map<number, ReturnType<typeof setTimeout>>,
	webview: vscode.Webview | undefined,
	persistAgents: () => void,
): void {
	const agent = agents.get(agentId);
	if (!agent) {return;}

	// Stop old file watching
	fileWatchers.get(agentId)?.close();
	fileWatchers.delete(agentId);
	const pt = pollingTimers.get(agentId);
	if (pt) { clearInterval(pt); }
	pollingTimers.delete(agentId);

	// Clear activity
	cancelWaitingTimer(agentId, waitingTimers);
	cancelPermissionTimer(agentId, permissionTimers);
	clearAgentActivity(agent, agentId, permissionTimers, webview);

	// Swap to new file
	agent.jsonlFile = newFilePath;
	agent.fileOffset = 0;
	agent.lineBuffer = '';
	agent.usage = { inputTokens: 0, outputTokens: 0, cacheCreationTokens: 0, cacheReadTokens: 0, model: null };
	persistAgents();

	// Start watching new file
	startFileWatching(agentId, newFilePath, agents, fileWatchers, pollingTimers, waitingTimers, permissionTimers, webview);
	readNewLines(agentId, agents, waitingTimers, permissionTimers, webview);
}

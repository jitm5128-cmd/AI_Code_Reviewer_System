
import * as vscode from "vscode";
import { spawn } from "child_process";
import * as path from "path";

let diagnosticCollection: vscode.DiagnosticCollection;

interface Issue {
    type?: string;
    code?: string;
    message?: string;
    line?: number | null;
    column?: number | null;
}

interface BridgeResponse {
    success: boolean;
    issues?: Issue[];
    error?: string;
}

function runAnalyzer(
    code: string,
    projectPath: string,
    pythonPath: string
): Promise<BridgeResponse> {
    return new Promise((resolve, reject) => {
        const bridgePath = path.join(
            __dirname, "..", "python", "bridge.py"
        );

        const child = spawn(pythonPath, [bridgePath], {
            cwd: projectPath,
            windowsHide: true
        });

        let stdout = "";
        let stderr = "";
        let finished = false;

        child.stdout.setEncoding("utf8");
        child.stderr.setEncoding("utf8");

        child.stdout.on("data", (data: string) => {
            stdout += data;
        });

        child.stderr.on("data", (data: string) => {
            stderr += data;
        });

        child.on("error", (error) => {
            if (!finished) {
                finished = true;
                reject(error);
            }
        });

        child.on("close", (exitCode) => {
            if (finished) {
                return;
            }

            finished = true;

            try {
                const response = JSON.parse(stdout) as BridgeResponse;

                if (!response.success) {
                    reject(new Error(
                        response.error || stderr || "Analysis failed."
                    ));
                    return;
                }

                resolve(response);
            } catch {
                reject(new Error(
                    stderr || `Invalid response. Exit code: ${exitCode}`
                ));
            }
        });

        child.stdin.end(JSON.stringify({ code, projectPath }));
    });
}

async function analyzeCurrentFile(): Promise<void> {
    const editor = vscode.window.activeTextEditor;

    if (!editor || editor.document.languageId !== "python") {
        vscode.window.showWarningMessage(
            "Please open a Python file first."
        );
        return;
    }

    const config = vscode.workspace.getConfiguration("aiCodeReviewer");
    const projectPath = config.get<string>(
        "projectPath", "C:\\AI-Code-Reviewer"
    );
    const pythonPath = config.get<string>("pythonPath", "python");

    try {
        const response = await vscode.window.withProgress(
            {
                location: vscode.ProgressLocation.Notification,
                title: "AI Code Reviewer: Analyzing..."
            },
            () => runAnalyzer(
                editor.document.getText(),
                projectPath,
                pythonPath
            )
        );

        const found: vscode.Diagnostic[] = [];
        const lineCount = editor.document.lineCount;

        for (const issue of response.issues || []) {
            if (typeof issue.line !== "number" || lineCount === 0) {
                continue;
            }

            const lineIndex = Math.max(
                0, Math.min(issue.line - 1, lineCount - 1)
            );
            const line = editor.document.lineAt(lineIndex);
            const start = Math.max(
                0, Math.min(issue.column ?? 0, line.text.length)
            );
            const end = Math.min(
                Math.max(start + 1, line.text.length),
                line.text.length
            );

            const range = new vscode.Range(
                lineIndex, start, lineIndex, end
            );

            const type = (issue.type || "").toLowerCase();
            let severity = vscode.DiagnosticSeverity.Information;

            if (type === "error" || type === "fatal") {
                severity = vscode.DiagnosticSeverity.Error;
            } else if (type === "warning") {
                severity = vscode.DiagnosticSeverity.Warning;
            }

            const diagnostic = new vscode.Diagnostic(
                range,
                `[${issue.code || "ISSUE"}] ${issue.message || "Code issue found"}`,
                severity
            );

            diagnostic.source = "AI Code Reviewer";
            found.push(diagnostic);
        }

        diagnosticCollection.set(editor.document.uri, found);

        vscode.window.showInformationMessage(
            `Analysis complete: ${found.length} issue(s) found.`
        );

        await vscode.commands.executeCommand(
            "workbench.actions.view.problems"
        );

    } catch (error) {
        vscode.window.showErrorMessage(
            `AI Code Reviewer: ${
                error instanceof Error ? error.message : String(error)
            }`
        );
    }
}

export function activate(context: vscode.ExtensionContext): void {
    diagnosticCollection =
        vscode.languages.createDiagnosticCollection("ai-code-reviewer");

    context.subscriptions.push(diagnosticCollection);

    context.subscriptions.push(
        vscode.commands.registerCommand(
            "aiCodeReviewer.analyze",
            analyzeCurrentFile
        )
    );
}

export function deactivate(): void {}


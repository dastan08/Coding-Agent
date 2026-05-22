/**
 * AI Coding Agent VSCode Extension
 */

import * as vscode from 'vscode';
import axios from 'axios';
import EventSource from 'eventsource';

let chatPanel: vscode.WebviewPanel | undefined;
let apiUrl: string;

export function activate(context: vscode.ExtensionContext) {
    console.log('AI Coding Agent extension activated');

    // Get configuration
    const config = vscode.workspace.getConfiguration('aiCodingAgent');
    apiUrl = config.get('apiUrl', 'http://localhost:8000');

    // Register commands
    context.subscriptions.push(
        vscode.commands.registerCommand('aiCodingAgent.chat', () => {
            showChatPanel(context);
        })
    );

    context.subscriptions.push(
        vscode.commands.registerCommand('aiCodingAgent.autonomous', async () => {
            const task = await vscode.window.showInputBox({
                prompt: 'Enter autonomous task',
                placeHolder: 'e.g., Add error handling to the login function'
            });

            if (task) {
                await runAutonomousTask(task);
            }
        })
    );

    context.subscriptions.push(
        vscode.commands.registerCommand('aiCodingAgent.explain', async () => {
            const editor = vscode.window.activeTextEditor;
            if (!editor) {
                vscode.window.showErrorMessage('No active editor');
                return;
            }

            const selection = editor.document.getText(editor.selection);
            if (!selection) {
                vscode.window.showErrorMessage('No code selected');
                return;
            }

            await explainCode(selection);
        })
    );

    context.subscriptions.push(
        vscode.commands.registerCommand('aiCodingAgent.refactor', async () => {
            const editor = vscode.window.activeTextEditor;
            if (!editor) {
                vscode.window.showErrorMessage('No active editor');
                return;
            }

            const selection = editor.document.getText(editor.selection);
            if (!selection) {
                vscode.window.showErrorMessage('No code selected');
                return;
            }

            await refactorCode(selection, editor);
        })
    );

    context.subscriptions.push(
        vscode.commands.registerCommand('aiCodingAgent.review', async () => {
            const editor = vscode.window.activeTextEditor;
            if (!editor) {
                vscode.window.showErrorMessage('No active editor');
                return;
            }

            const selection = editor.document.getText(editor.selection);
            if (!selection) {
                vscode.window.showErrorMessage('No code selected');
                return;
            }

            await reviewCode(selection);
        })
    );

    context.subscriptions.push(
        vscode.commands.registerCommand('aiCodingAgent.generateDocs', async () => {
            const editor = vscode.window.activeTextEditor;
            if (!editor) {
                vscode.window.showErrorMessage('No active editor');
                return;
            }

            const selection = editor.document.getText(editor.selection);
            if (!selection) {
                vscode.window.showErrorMessage('No code selected');
                return;
            }

            await generateDocs(selection, editor);
        })
    );

    context.subscriptions.push(
        vscode.commands.registerCommand('aiCodingAgent.indexRepo', async () => {
            await indexRepository();
        })
    );

    // Auto-index on startup if enabled
    if (config.get('autoIndex', false)) {
        indexRepository();
    }
}

function showChatPanel(context: vscode.ExtensionContext) {
    if (chatPanel) {
        chatPanel.reveal();
        return;
    }

    chatPanel = vscode.window.createWebviewPanel(
        'aiCodingAgentChat',
        'AI Coding Agent',
        vscode.ViewColumn.Two,
        {
            enableScripts: true,
            retainContextWhenHidden: true
        }
    );

    chatPanel.webview.html = getChatHtml();

    chatPanel.webview.onDidReceiveMessage(
        async (message) => {
            switch (message.command) {
                case 'send':
                    await handleChatMessage(message.text, chatPanel!);
                    break;
            }
        },
        undefined,
        context.subscriptions
    );

    chatPanel.onDidDispose(() => {
        chatPanel = undefined;
    });
}

async function handleChatMessage(message: string, panel: vscode.WebviewPanel) {
    try {
        const config = vscode.workspace.getConfiguration('aiCodingAgent');
        const useRAG = config.get('useRAG', true);

        // Use regular POST request (streaming not supported in EventSource with POST)
        const response = await axios.post(`${apiUrl}/chat`, {
            message,
            use_rag: useRAG,
            stream: false
        });

        panel.webview.postMessage({
            command: 'response',
            text: response.data.response,
            streaming: false
        });
    } catch (error: any) {
        panel.webview.postMessage({
            command: 'error',
            text: error.message || 'An error occurred'
        });
    }
}

async function runAutonomousTask(task: string) {
    return vscode.window.withProgress(
        {
            location: vscode.ProgressLocation.Notification,
            title: 'Running autonomous task...',
            cancellable: false
        },
        async (progress) => {
            try {
                progress.report({ message: 'Planning...' });

                const response = await axios.post(`${apiUrl}/autonomous`, { task });
                const result = response.data;

                if (result.success) {
                    // Show plan
                    const planMessage = `Plan (${result.plan.length} steps):\n${result.plan.map((s: string, i: number) => `${i + 1}. ${s}`).join('\n')}`;

                    vscode.window.showInformationMessage(planMessage);

                    // Show result
                    const doc = await vscode.workspace.openTextDocument({
                        content: result.final_answer,
                        language: 'markdown'
                    });

                    await vscode.window.showTextDocument(doc);
                } else {
                    vscode.window.showErrorMessage(`Task failed: ${result.error}`);
                }
            } catch (error: any) {
                vscode.window.showErrorMessage(`Error: ${error.message}`);
            }
        }
    );
}

async function explainCode(code: string) {
    const message = `Explain this code:\n\n\`\`\`\n${code}\n\`\`\``;

    try {
        const response = await axios.post(`${apiUrl}/chat`, {
            message,
            use_rag: true,
            stream: false
        });

        const doc = await vscode.workspace.openTextDocument({
            content: response.data.response,
            language: 'markdown'
        });

        await vscode.window.showTextDocument(doc, vscode.ViewColumn.Beside);
    } catch (error: any) {
        vscode.window.showErrorMessage(`Error: ${error.message}`);
    }
}

async function refactorCode(code: string, editor: vscode.TextEditor) {
    const message = `Refactor this code to improve quality:\n\n\`\`\`\n${code}\n\`\`\``;

    try {
        const response = await axios.post(`${apiUrl}/chat`, {
            message,
            use_rag: false,
            stream: false
        });

        // Show refactored code and ask if user wants to apply
        const apply = await vscode.window.showInformationMessage(
            'Apply refactoring?',
            'Yes',
            'No',
            'Show Diff'
        );

        if (apply === 'Yes') {
            editor.edit((editBuilder) => {
                editBuilder.replace(editor.selection, response.data.response);
            });
        } else if (apply === 'Show Diff') {
            const doc = await vscode.workspace.openTextDocument({
                content: response.data.response,
                language: editor.document.languageId
            });

            await vscode.window.showTextDocument(doc, vscode.ViewColumn.Beside);
        }
    } catch (error: any) {
        vscode.window.showErrorMessage(`Error: ${error.message}`);
    }
}

async function reviewCode(code: string) {
    const message = `Review this code and suggest improvements:\n\n\`\`\`\n${code}\n\`\`\``;

    try {
        const response = await axios.post(`${apiUrl}/chat`, {
            message,
            use_rag: false,
            stream: false
        });

        const doc = await vscode.workspace.openTextDocument({
            content: response.data.response,
            language: 'markdown'
        });

        await vscode.window.showTextDocument(doc, vscode.ViewColumn.Beside);
    } catch (error: any) {
        vscode.window.showErrorMessage(`Error: ${error.message}`);
    }
}

async function generateDocs(code: string, editor: vscode.TextEditor) {
    const message = `Generate documentation for this code:\n\n\`\`\`\n${code}\n\`\`\``;

    try {
        const response = await axios.post(`${apiUrl}/chat`, {
            message,
            use_rag: false,
            stream: false
        });

        // Insert docs above the selected code
        editor.edit((editBuilder) => {
            editBuilder.insert(editor.selection.start, response.data.response + '\n');
        });

        vscode.window.showInformationMessage('Documentation generated!');
    } catch (error: any) {
        vscode.window.showErrorMessage(`Error: ${error.message}`);
    }
}

async function indexRepository() {
    return vscode.window.withProgress(
        {
            location: vscode.ProgressLocation.Notification,
            title: 'Indexing repository...',
            cancellable: false
        },
        async (progress) => {
            try {
                const workspaceFolder = vscode.workspace.workspaceFolders?.[0];
                if (!workspaceFolder) {
                    vscode.window.showErrorMessage('No workspace folder open');
                    return;
                }

                const response = await axios.post(`${apiUrl}/index`, {
                    path: workspaceFolder.uri.fsPath,
                    force_reindex: false
                });

                if (response.data.success) {
                    const stats = response.data.stats;
                    vscode.window.showInformationMessage(
                        `Indexed ${stats.indexed_files} files (${stats.total_chunks} chunks)`
                    );
                }
            } catch (error: any) {
                vscode.window.showErrorMessage(`Indexing failed: ${error.message}`);
            }
        }
    );
}

function getChatHtml(): string {
    return `
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Coding Agent</title>
    <style>
        body {
            font-family: var(--vscode-font-family);
            padding: 10px;
            color: var(--vscode-foreground);
            background-color: var(--vscode-editor-background);
        }
        #chat-container {
            display: flex;
            flex-direction: column;
            height: 100vh;
        }
        #messages {
            flex: 1;
            overflow-y: auto;
            margin-bottom: 10px;
            padding: 10px;
            border: 1px solid var(--vscode-panel-border);
            border-radius: 4px;
        }
        .message {
            margin-bottom: 15px;
            padding: 10px;
            border-radius: 4px;
        }
        .user-message {
            background-color: var(--vscode-input-background);
            text-align: right;
        }
        .assistant-message {
            background-color: var(--vscode-editor-inactiveSelectionBackground);
        }
        #input-container {
            display: flex;
            gap: 10px;
        }
        #message-input {
            flex: 1;
            padding: 8px;
            background-color: var(--vscode-input-background);
            color: var(--vscode-input-foreground);
            border: 1px solid var(--vscode-input-border);
            border-radius: 4px;
        }
        button {
            padding: 8px 16px;
            background-color: var(--vscode-button-background);
            color: var(--vscode-button-foreground);
            border: none;
            border-radius: 4px;
            cursor: pointer;
        }
        button:hover {
            background-color: var(--vscode-button-hoverBackground);
        }
    </style>
</head>
<body>
    <div id="chat-container">
        <div id="messages"></div>
        <div id="input-container">
            <input type="text" id="message-input" placeholder="Ask me anything..." />
            <button onclick="sendMessage()">Send</button>
        </div>
    </div>

    <script>
        const vscode = acquireVsCodeApi();
        const messagesDiv = document.getElementById('messages');
        const messageInput = document.getElementById('message-input');

        messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                sendMessage();
            }
        });

        function sendMessage() {
            const text = messageInput.value.trim();
            if (!text) return;

            // Add user message
            addMessage(text, 'user');

            // Send to extension
            vscode.postMessage({
                command: 'send',
                text: text
            });

            messageInput.value = '';
        }

        function addMessage(text, sender) {
            const messageDiv = document.createElement('div');
            messageDiv.className = \`message \${sender}-message\`;
            messageDiv.textContent = text;
            messagesDiv.appendChild(messageDiv);
            messagesDiv.scrollTop = messagesDiv.scrollHeight;
        }

        window.addEventListener('message', event => {
            const message = event.data;

            switch (message.command) {
                case 'response':
                    addMessage(message.text, 'assistant');
                    break;
                case 'error':
                    addMessage('Error: ' + message.text, 'assistant');
                    break;
            }
        });
    </script>
</body>
</html>
    `;
}

export function deactivate() {}

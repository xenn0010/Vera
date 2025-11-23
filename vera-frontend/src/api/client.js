// Basic API Client for V.E.R.A Backend

// Note: In a real MCP setup, we would use an MCP client library.
// For this MVP, we are assuming the MCP server exposes HTTP endpoints via FastAPI/FastMCP
// or we are using a simple JSON-RPC bridge.
// Since FastMCP exposes tools, we might need to wrap them in a route or use the MCP protocol.
// For simplicity in this step, we'll assume we can call tools via a generic /call endpoint if FastMCP supports it,
// OR we will add a simple FastAPI route wrapper in server.py in the next step if needed.

// Let's assume a simple POST /mcp/call structure for now, or direct routes if we add them.
// To make it robust, let's update server.py to mount a FastAPI app that exposes these specific routes.

const BASE_URL = '/api';

export const api = {
    async sendMessage(projectId, content) {
        // 1. Save User Message
        await this.callTool('save_chat_message', { project_id: projectId, role: 'user', content });

        // 2. Get AI Response (Simulated logic here, or call a specific 'chat' tool)
        // For V.E.R.A, the "chat" is usually a command.
        // Let's assume we send the command to the agent.

        // For now, we'll just echo back or trigger a pipeline if it detects a command.
        const response = "I received your command: " + content;

        // 3. Save AI Message
        await this.callTool('save_chat_message', { project_id: projectId, role: 'assistant', content: response });

        return response;
    },

    async getHistory(projectId) {
        return await this.callTool('get_chat_history', { project_id: projectId });
    },

    async runPipeline(videoPath, prompt, clickX, clickY, projectId) {
        return await this.callTool('run_full_pipeline', {
            video_path: videoPath,
            prompt: prompt,
            click_x: clickX,
            click_y: clickY,
            project_id: projectId
        });
    },

    async callTool(toolName, args) {
        // This expects the backend to have a generic tool execution endpoint
        // We will need to ensure server.py has this.
        const res = await fetch(`${BASE_URL}/tools/${toolName}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(args)
        });
        return await res.json();
    }
};

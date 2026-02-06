export interface UserRead {
    id: string;
    email: string;
    name: string;
}

export interface Token {
    access_token: string;
    token_type: string;
}

export interface UserCreate {
    email: string;
    name: string;
    password: string;
}

export interface UserLogin {
    email: string;
    password: string;
}

export interface TaskCreate {
    title: string;
    description?: string;
}

export interface TaskRead {
    id: number;
    title: string;
    description?: string;
    completed: boolean;
    user_id: string;
    created_at: string;
    updated_at: string;
}

// Custom Error Classes for specific handling
export class AuthError extends Error {
    constructor(message = "Authentication required or session expired.") {
        super(message);
        this.name = "AuthError";
    }
}

export class ForbiddenError extends Error {
    constructor(message = "You do not have permission to perform this action.") {
        super(message);
        this.name = "ForbiddenError";
    }
}

const normalizeUrl = (url: string) => url.replace(/([^:]\/)\/+/g, '$1');

const API_BASE_URL = normalizeUrl(
  (process.env.NEXT_PUBLIC_API_BASE_URL || "https://muhammadjibran-phase-03.hf.space")
).replace(/\/+$/, '');

async function apiRequest<T>(
    method: string,
    path: string,
    data?: any,
    token?: string
): Promise<T> {
    const fullPath = path.startsWith('/') ? path : '/' + path; // Ensure path always starts with a slash
    let headers: HeadersInit = {
        'Content-Type': 'application/json',
    };

    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }

    const response = await fetch(`${API_BASE_URL}${fullPath}`, {
        method,
        headers,
        credentials: 'include', // Important for cookies/sessions
        body: data ? JSON.stringify(data) : undefined,
    });

    if (!response.ok) {
        if (response.status === 401) {
            throw new AuthError();
        }
        if (response.status === 403) {
            throw new ForbiddenError();
        }

        let errorData;
        try {
            errorData = await response.json();
        } catch (e) {
            errorData = { detail: response.statusText };
        }
        throw new Error(errorData.detail || "API request failed");
    }

    // Handle 204 No Content for DELETE
    if (response.status === 204) {
        return {} as T;
    }

    return response.json() as Promise<T>;
}

// Auth API calls
export const signup = async (userData: UserCreate): Promise<UserRead> => {
    return apiRequest<UserRead>("POST", "/signup", userData);
};

// ✅ FIXED: Added credentials: 'include' for login
export const login = async (loginData: UserLogin): Promise<Token> => {
    const formBody = new URLSearchParams();
    formBody.append("username", loginData.email);
    formBody.append("password", loginData.password);

    const response = await fetch(`${API_BASE_URL}/login`, {
        method: "POST",
        headers: {
            "Content-Type": "application/x-www-form-urlencoded",
        },
        credentials: 'include', // ✅ Important for cookies
        body: formBody.toString(),
    });

    if (!response.ok) {
        let errorData;
        try {
            errorData = await response.json();
        } catch (e) {
            errorData = { detail: response.statusText };
        }
        throw new Error(errorData.detail || "Login failed");
    }
    return response.json() as Promise<Token>;
};

// User API calls
export const fetchCurrentUser = async (token: string): Promise<UserRead> => {
    return apiRequest<UserRead>("GET", "/me", undefined, token);
};

// Task API calls
export const createTask = async (userId: string, taskData: TaskCreate, token: string): Promise<TaskRead> => {
    return apiRequest<TaskRead>("POST", `/${userId}/tasks`, taskData, token);
};

export const fetchTasks = async (userId: string, token: string): Promise<TaskRead[]> => {
    return apiRequest<TaskRead[]>("GET", `/${userId}/tasks`, undefined, token);
};

export const fetchTaskById = async (userId: string, taskId: number, token: string): Promise<TaskRead> => {
    return apiRequest<TaskRead>("GET", `/${userId}/tasks/${taskId}`, undefined, token);
};

export const updateTask = async (userId: string, taskId: number, taskData: TaskCreate, token: string): Promise<TaskRead> => {
    return apiRequest<TaskRead>("PUT", `/${userId}/tasks/${taskId}`, taskData, token);
};

export const deleteTask = async (userId: string, taskId: number, token: string): Promise<void> => {
    return apiRequest<void>("DELETE", `/${userId}/tasks/${taskId}`, undefined, token);
};

export const toggleTaskCompletion = async (userId: string, taskId: number, completed: boolean, token: string): Promise<TaskRead> => {
    return apiRequest<TaskRead>("PATCH", `/${userId}/tasks/${taskId}/complete`, { completed }, token);
};

// Chatbot API calls
export interface ChatResponse {
    conversation_id: number;
    response: string;
    tool_calls: Array<{ tool: string; result: any; }>; // Define a more specific type if tool_calls structure is known
}

export const chatSendMessage = async (
    userId: string,
    conversationId: number | undefined,
    message: string,
    token: string
): Promise<ChatResponse> => {
    const requestBody: { conversation_id?: number; message: string } = { message };
    if (conversationId !== undefined) {
        requestBody.conversation_id = conversationId;
    }
    return apiRequest<ChatResponse>("POST", `/${userId}/chat`, requestBody, token);
};

export interface MessageRead {
    id: number;
    conversation_id: number;
    role: 'user' | 'assistant';
    content: string;
    created_at: string; // ISO format string
}

export const fetchConversationMessages = async (
    userId: string,
    conversationId: number,
    token: string
): Promise<MessageRead[]> => {
    return apiRequest<MessageRead[]>("GET", `/${userId}/conversations/${conversationId}/messages`, undefined, token);
};
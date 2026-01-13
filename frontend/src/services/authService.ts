/**
 * 认证服务 - 登录、登出、Token管理
 */
import { apiClient } from '../utils/axios';

/**
 * 登录请求参数
 */
export interface LoginRequest {
  username: string;
  password: string;
}

/**
 * 注册请求参数
 */
export interface RegisterRequest {
  username: string;
  password: string;
  confirm_password: string;
  email?: string;
  full_name?: string;
}

/**
 * 登录响应数据
 */
export interface LoginResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
  user: {
    id: number;
    username: string;
    email?: string;
    full_name?: string;
    role: string;
    is_active: number;
    created_at: string;
    last_login_at?: string;
  };
}

/**
 * 注册响应数据
 */
export interface RegisterResponse {
  id: number;
  username: string;
  email?: string;
  full_name?: string;
  role: string;
  is_active: number;
  created_at: string;
  last_login_at?: string;
}

/**
 * 当前用户信息
 */
export interface UserInfo {
  id: number;
  username: string;
  email?: string;
  full_name?: string;
  role: string;
  is_active: number;
  created_at: string;
  last_login_at?: string;
}

/**
 * 认证服务类
 */
export class AuthService {
  /**
   * 登录
   */
  static async login(username: string, password: string): Promise<LoginResponse> {
    const formData = new URLSearchParams();
    formData.append('username', username);
    formData.append('password', password);

    const response = await apiClient.post<LoginResponse>('/auth/login', formData, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded'
      }
    });

    // 保存token到localStorage
    const data = response.data;
    if (data.access_token) {
      localStorage.setItem('token', data.access_token);
      localStorage.setItem('user_info', JSON.stringify(data.user));
    }

    return data;
  }

  /**
   * 注册
   */
  static async register(data: RegisterRequest): Promise<RegisterResponse> {
    const response = await apiClient.post<RegisterResponse>('/auth/register', data);
    return response.data;
  }

  /**
   * 登出
   */
  static logout(): void {
    localStorage.removeItem('token');
    localStorage.removeItem('user_info');
    // 跳转到登录页
    window.location.href = '/login';
  }

  /**
   * 获取当前token
   */
  static getToken(): string | null {
    return localStorage.getItem('token');
  }

  /**
   * 检查是否已登录
   */
  static isAuthenticated(): boolean {
    const token = this.getToken();
    return !!token;
  }

  /**
   * 获取当前用户信息
   */
  static getCurrentUser(): UserInfo | null {
    const userInfoStr = localStorage.getItem('user_info');
    if (userInfoStr) {
      try {
        return JSON.parse(userInfoStr);
      } catch {
        return null;
      }
    }
    return null;
  }

  /**
   * 获取当前用户信息（从API）
   */
  static async fetchCurrentUser(): Promise<UserInfo> {
    const token = this.getToken();
    if (!token) {
      throw new Error('未登录');
    }

    const response = await apiClient.get<UserInfo>('/auth/me', {
      headers: {
        Authorization: `Bearer ${token}`
      }
    });

    // 更新本地用户信息
    const data = response.data;
    localStorage.setItem('user_info', JSON.stringify(data));

    return data;
  }
}

export default AuthService;

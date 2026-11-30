import axios from "axios";
import base from "./base";
import router from "@/router/index";
import { Message } from 'element-ui';
import store from '@/store';

let isRefreshing = false;
let requestsQueue = [];
let hasLoggedOut = false; // ✅ 防止重复登出提示和跳转

// ✅ 网络错误提示去重：记录最近一次提示时间和消息
let lastNetworkErrorTime = 0;
const NETWORK_ERROR_DEDUPE_WINDOW = 1500; // 1.5 秒内同一网络错误只提示一次

function showNetworkErrorOnce(msg) {
  const now = Date.now();
  if (now - lastNetworkErrorTime < NETWORK_ERROR_DEDUPE_WINDOW) return;
  lastNetworkErrorTime = now;
  Message.error(msg);
}

const service = axios.create({
  baseURL: base.baseUrl,
  timeout: 5000,
  withCredentials: true // ✅ 自动携带 HttpOnly Cookie
});

// 请求拦截器（无需手动加 token）
service.interceptors.request.use(
  config => config,
  error => Promise.reject(error)
);

// 响应拦截器
service.interceptors.response.use(
  res => res,
  async error => {
    const { response, config } = error;

    // ❗ 无响应（网络断开、超时、DNS 失败等）→ 去重提示
    if (!response) {
      // 超时单独提示（可选：也走去重）
      if (error.code === 'ECONNABORTED') {
        showNetworkErrorOnce('请求超时，请稍后重试');
      } else {
        showNetworkErrorOnce('网络连接失败，请检查您的网络设置');
      }
      error.__handled = true;
      return Promise.reject(error);
    }

    // 提取统一后的错误信息（兼容后端的各种返回格式）
    const errorData = response.data || {};
    const errmsg = errorData.message || errorData.detail || errorData.error || '请求失败，请稍后再试';

    // 🔑 401 未授权
    if (response.status === 401) {
      // 🚨 单设备登录拦截：如果信息包含“其他设备”，直接强制登出，不要去刷新Token
      if (errmsg.includes('其他地方') || errmsg.includes('下线')) {
        
        handleLogout(errmsg);
        error.__handled = true;
        return Promise.reject(error);
      }
      if (!isRefreshing) {
        isRefreshing = true;
        try {
          const url = new URL(base.token_refresh, base.baseUrl).toString();
          const res = await axios.post(url, {}, { withCredentials: true });
          if (res.data.code === 200) {
            requestsQueue.forEach(cb => cb());
            requestsQueue = [];
            return service(config);
          } else {
            clearRequestQueue();
            handleLogout('登录已过期');
            return Promise.reject('登录已过期');
          }
        } catch (e) {
          clearRequestQueue();
          handleLogout('登录已过期');
          return Promise.reject(e);
        } finally {
          isRefreshing = false;
        }
      } else {
        return new Promise(resolve => {
          requestsQueue.push(() => resolve(service(config)));
        });
      }
    }

    // 🚫 403 权限不足（你新增的逻辑）
    if (response.status === 403) {
      const msg = errmsg || '您没有权限执行此操作';
      Message.error(msg);
      error.__handled = true;
      return Promise.reject(error);
    }

    // ⚠️ 400 参数错误
    if (response.status === 400) {
      const msg = errmsg || '请求参数错误，请检查';
      Message.error(msg);
      error.__handled = true;
    }

    // 🚫 404 资源未找到
    if (response.status === 404) {
      const msg = errmsg || '请求的资源不存在';
      Message.error(msg);
      error.__handled = true;
    }

    // 🔥 500 服务器错误
    if (response.status === 500) {
      const msg = errmsg || '服务器内部错误，请稍后再试';
      Message.error(msg);
      error.__handled = true;
    }

    // ⏱️ 请求超时
    if (error.code === 'ECONNABORTED') {
      Message.error('请求超时，请稍后重试');
      error.__handled = true;
    }

    // 📦 其他错误（排除 401，避免重复提示）
    if (![400, 401, 403, 404, 500].includes(response.status)) {
      const msg = errmsg || '请求失败，请稍后再试';
      Message.error(msg);
      error.__handled = true;
    }

    return Promise.reject(error);
  }
);


// ✅ 清空挂起请求队列
function clearRequestQueue() {
  requestsQueue = [];
}

// ✅ 统一登出处理（防止重复执行）
function handleLogout(msg) {
  if (hasLoggedOut) return;
  hasLoggedOut = true;
  store.commit('LoginModule/clearUser');
  store.dispatch('PermissionModule/clearPermissions');
  store.dispatch('MenuStateModule/clearAllMenus');
  store.dispatch('LockModule/clearLock');
  Message.error(msg);
  router.push({ name: 'Login' });
}

// ✅ 登录成功后建议调用此方法重置登出标志
export function resetLogoutFlag() {
  hasLoggedOut = false;
}

export default service;

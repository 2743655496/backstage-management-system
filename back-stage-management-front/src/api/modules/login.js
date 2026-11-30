/**
 * 登录模块所有的请求函数
 */
import ajax from "@/api/ajax"
import base from "@/api/base"


/**
 * 登录
 * 参数：username,password,slider_token,remember
 */
export const toLogin = (data) => {
  return ajax.post(base.login, data)
}

/**
 * 滑块验证接口
 * 参数：trail
 */

export const toslider_verify = (data) => {
  return ajax.post(base.slider_verify, data)
}

/**
 * 检查当前token是否失效
 */
export const checkAuthStatus = () => {
  return ajax.get(base.checklogin);
}

/**
 * 退出登录
 */
export const toLogout = () => {
  return ajax.post(base.logout);
}

/**
 * 获取权限信息
 */
export const toGetPermission = () => {
  return ajax.get(base.get_permission);
}


/**
 * 手机号发送验证码
 */
export const toSendSms = (data) => {
  return ajax.post(base.send_sms, data)
}

/**
 * 手机号登录
 */
export const toPhoneLogin = (data) => {
  return ajax.post(base.phone_login, data)
}


// src/api/modules/qiniu.js
import ajax from "@/api/ajax"
import base from "@/api/base"

/**
 * 获取七牛云上传凭证
 * @param {Object} params - 直接接收具体的参数对象，如 { ext: 'png' }
 */
export const toGetQiniuToken = (params) => {
  // 因为你要传 query 参数，所以在 axios 里要用 { params }
  return ajax.get(base.get_qiniu_token, { params })
}
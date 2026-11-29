import axios from 'axios';
import {toGetQiniuToken} from '@/api/modules/qiniu'; // 你的 axios 实例 (用于请求后端获取 token)

/**
 * 七牛云前端直传通用工具函数
 * 
 * @param {File} file - 要上传的文件对象 (必填)
 * @param {Object} options - 配置项 (可选)
 * @param {Function} options.onProgress - 上传进度回调 (percent) => {}
 * @param {String} options.prefix - 文件存放目录前缀，默认 'uploads'
 * @param {Number} options.maxSize - 最大限制大小(MB)，默认 5
 * @param {Array} options.allowedTypes - 允许的类型，默认只允许图片
 * @returns {Promise<String>} - 返回拼接好的完整图片访问 URL
 */
export const uploadToQiniu = async (file, options = {}) => {
  // ================= 1. 默认配置与合并 =================
  const {
    onProgress = () => {},
    prefix = 'uploads',
    maxSize = 5,
    allowedTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp'],
  } = options;

  // ================= 2. 前端预校验 =================
  if (!file) throw new Error('未选择文件');
  
  if (!allowedTypes.includes(file.type)) {
    throw new Error('文件格式不支持，请上传 JPG/PNG/GIF/WEBP 格式的图片');
  }
  
  if (file.size / 1024 / 1024 > maxSize) {
    throw new Error(`文件大小不能超过 ${maxSize}MB`);
  }

  // 提取后缀
  const ext = file.name.split('.').pop().toLowerCase() || 'png';

  // ================= 3. 向后端请求上传凭证 =================
   const tokenRes = await toGetQiniuToken({ ext, prefix });

  if (!tokenRes.data || !tokenRes.data.success) {
    throw new Error(tokenRes.data?.message || '获取上传凭证失败');
  }

  const { token, key, upload_url, domain } = tokenRes.data.data;

  // ================= 4. 构建 FormData 并直传七牛 =================
  const formData = new FormData();
  formData.append('token', token);
  formData.append('key', key);
  formData.append('file', file);

  // ⚠️ 注意：这里必须用原生的 axios，不能带你自己封装的拦截器和 baseURL，
  // 否则 Request URL 会变成你自己后端的地址。
  const uploadRes = await axios.post(upload_url, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 30000, // 上传大文件超时时间放宽
    onUploadProgress: (progressEvent) => {
      if (progressEvent.total) {
        const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total);
        onProgress(percent);
      }
    },
  });

  // ================= 5. 返回完整访问链接 =================
  // uploadRes.data.key 是七牛返回的真实 key
  const realKey = uploadRes.data.key || key;
  const finalUrl = `${domain.replace(/\/$/, '')}/${realKey.replace(/^\//, '')}`;

  return finalUrl;
};
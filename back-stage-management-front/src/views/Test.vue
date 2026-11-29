<template>
  <div class="avatar-uploader">
    <!-- 预览区域 -->
    <div class="avatar-preview" v-if="form.avatar">
      <img :src="form.avatar" alt="头像" />
      <div class="mask" @click="clearAvatar">删除</div>
    </div>
    
    <!-- 上传按钮 -->
    <!-- 👇 修复：这里加上了 @click="triggerSelect" -->
    <div class="upload-btn" v-else @click="triggerSelect">
      <i class="el-icon-plus"></i>
      <!-- 👇 把 input 移出/或依然放这里都可以，它处于隐藏状态 -->
      <input 
        type="file" 
        ref="fileInput" 
        accept="image/*" 
        @change="handleFileChange" 
        style="display: none" 
      />
    </div>

    <!-- 进度条 -->
    <el-progress 
      v-if="uploading" 
      :percentage="uploadProgress" 
      :status="uploadProgress === 100 ? 'success' : ''"
      style="margin-top: 10px;"
    />
  </div>
</template>

<script>
import { uploadToQiniu } from '@/utils/qiniuUploader';

export default {
  data() {
    return {
      form: {
        avatar: ''
      },
      uploading: false,
      uploadProgress: 0
    };
  },
  methods: {
    // 触发选择文件
    triggerSelect() {
      if (this.uploading) return;
      this.$refs.fileInput.click();
    },

    // 处理文件选择
    async handleFileChange(e) {
      const file = e.target.files[0];
      e.target.value = ''; // 允许重复选择同一张图
      if (!file) return;

      this.uploading = true;
      this.uploadProgress = 0;

      try {
        // 调用封装好的工具函数
        const imageUrl = await uploadToQiniu(file, {
          prefix: 'avatars', // 后端配置的 avatars 目录
          maxSize: 5,        // 限制 5MB
          onProgress: (percent) => {
            this.uploadProgress = percent;
          }
        });

        // 上传成功，保存 URL 到表单
        this.form.avatar = imageUrl.replace('https://', 'http://');
        console.log(this.form.avatar)
        this.$message.success('头像上传成功');
        
      } catch (error) {
        // 捕获校验失败或网络错误
        this.$message.error(error.message || '上传失败，请重试');
      } finally {
        this.uploading = false;
        this.uploadProgress = 0;
      }
    },

    // 删除头像
    clearAvatar() {
      this.form.avatar = '';
    }
  }
};
</script>

<style scoped>
.avatar-uploader { display: flex; flex-direction: column; }
.avatar-preview { position: relative; width: 100px; height: 100px; border-radius: 50%; overflow: hidden; }
.avatar-preview img { width: 100%; height: 100%; object-fit: cover; }
.avatar-preview .mask { position: absolute; bottom: 0; width: 100%; background: rgba(0,0,0,0.5); color: #fff; text-align: center; font-size: 12px; cursor: pointer; line-height: 20px; }
.upload-btn { width: 100px; height: 100px; border: 1px dashed #d9d9d9; border-radius: 50%; display: flex; justify-content: center; align-items: center; cursor: pointer; color: #8c939d; font-size: 28px; }
.upload-btn:hover { border-color: #409eff; color: #409eff; }
</style>
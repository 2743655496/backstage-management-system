<template>
  <el-container class="loginform" :style="background_color_style">
    <el-header></el-header>
    <el-main>
      <div class="form">
        <h1
          style="
            font-family: 'Georgia', serif;
            font-size: 32px;
            font-style: italic;
          "
        >
          {{ $t("login.title") }}
        </h1>
        <p style="color: #909399; font-size: 16px; margin-top: 6px">
          手机号快捷登录
        </p>

        <el-form
          ref="loginForm"
          :rules="rules"
          :model="form"
          label-width="65px"
          class="login_form"
          :class="!isLightOn ? 'light-mode' : 'dark-mode'"
        >
          <!-- 手机号 -->
          <el-form-item label="手机号" prop="phone">
            <el-input
              v-model="form.phone"
              placeholder="请输入手机号"
              maxlength="11"
              clearable
            ></el-input>
          </el-form-item>

          <!-- 滑块验证 -->
          <el-form-item prop="sliderprop" :label-width="'0px'">
            <SliderVerify
              ref="slider"
              @pass="handleVerifySuccess"
              :text="$t('login.SliderVerify_text')"
              :successText="$t('login.SliderVerify_successText')"
            />
          </el-form-item>

          <!-- 短信验证码 -->
          <el-form-item label="验证码" prop="code">
            <div class="code-wrapper">
              <el-input
                v-model="form.code"
                placeholder="请输入6位验证码"
                maxlength="6"
                @keyup.enter.native="handleLogin"
              ></el-input>
              <el-button
                type="primary"
                plain
                class="send-code-btn"
                :disabled="!canSendCode || countdown > 0"
                @click="sendSmsCode"
              >
                {{ countdown > 0 ? `${countdown}s 后重发` : "获取验证码" }}
              </el-button>
            </div>
          </el-form-item>
        </el-form>

        <div class="remember_me">
          <div class="remember_me_left">
            <el-checkbox
              v-model="form.remember"
              :class="!isLightOn ? 'light-mode' : 'dark-mode'"
              >{{ $t("login.remember_me") }}</el-checkbox
            >
          </div>
          <div class="remember_me_right">
            <el-link
              :underline="false"
              type="primary"
              @click="router_path('/auth/login')"
              >账号密码登录</el-link
            >
          </div>
        </div>

        <el-button
          type="primary"
          round
          class="loginbutton"
          :loading="loading"
          @click="handleLogin"
          >{{ $t("login.login_button") }}</el-button
        >

        <!-- 第三方登录图标 -->
        <div
          :class="!isLightOn ? 'divider-light-mode' : 'divider-dark-mode'"
          style="margin-top: 20px"
        >
          <el-divider content-position="center">{{
            $t("login.login_else")
          }}</el-divider>
        </div>
        <div class="social-login-container">
          <button :class="['social-btn', !isLightOn ? 'ghost' : 'ghost2']">
            <i class="iconfont icon-github-fill"></i>
          </button>
          <button :class="['social-btn', !isLightOn ? 'ghost' : 'ghost2']">
            <i class="iconfont icon-weixin"></i>
          </button>
          <button :class="['social-btn', !isLightOn ? 'ghost' : 'ghost2']">
            <i class="iconfont icon-QQ"></i>
          </button>
          <button :class="['social-btn', !isLightOn ? 'ghost' : 'ghost2']">
            <i class="iconfont icon-weibo"></i>
          </button>
        </div>
      </div>
    </el-main>
    <el-footer style="height: 30px; font-size: 10px">
      <span>© 2025 the-end-of-the-dream. All rights reserved.</span>
    </el-footer>
  </el-container>
</template>

<script>
import SliderVerify from "@/components/Login/SliderVerify.vue";
import { mapGetters } from "vuex";
import {
  toslider_verify,
  toPhoneLogin,
  toSendSms,
} from "@/api/modules/login.js"; // 引入你原来的滑块验证 API

export default {
  components: {
    SliderVerify,
  },
  computed: {
    ...mapGetters("LightModule", ["isLightOn"]),
    background_color_style() {
      return {
        backgroundColor: !this.isLightOn ? "#000000" : "white",
        color: !this.isLightOn ? "white" : "black",
      };
    },
    // 判断是否可以发送验证码（手机号格式正确 + 滑块已通过）
    canSendCode() {
      const phoneRegex = /^1[3-9]\d{9}$/;
      return phoneRegex.test(this.form.phone) && this.isPassed;
    },
  },
  data() {
    return {
      isPassed: false,
      loading: false,
      countdown: 0,
      timer: null,
      form: {
        remember: false,
        phone: "",
        code: "",
        sliderToken: "",
      },
      rules: {
        phone: [
          { required: true, message: "请输入手机号", trigger: "blur" },
          {
            pattern: /^1[3-9]\d{9}$/,
            message: "请输入正确的手机号格式",
            trigger: "blur",
          },
        ],
        code: [
          { required: true, message: "请输入短信验证码", trigger: "blur" },
          { len: 6, message: "验证码长度为6位", trigger: "blur" },
        ],
        sliderprop: [
          {
            validator: (rule, value, callback) => {
              if (this.isPassed) {
                callback();
              } else {
                callback(new Error("请完成滑块验证"));
              }
            },
            trigger: "change",
          },
        ],
      },
    };
  },
  methods: {
    // 滑块验证成功
    handleVerifySuccess(trail) {
      toslider_verify({ trail: trail })
        .then((res) => {
          if (res.status === 200 && res.data.success) {
            this.form.sliderToken = res.data.token;
            this.$message.success("滑块验证通过");
            this.isPassed = true;
            this.$refs.loginForm.clearValidate("sliderprop");
          } else {
            this.$message.error("滑块验证失败");
            this.$refs.slider.resetSlider();
            this.isPassed = false;
          }
        })
        .catch((err) => {
          if (!err.__handled) {
            this.$message.error(err.response?.data?.message || "滑块验证异常");
          }
          this.$refs.slider.resetSlider();
          this.isPassed = false;
        });
    },

    // 发送短信验证码
    async sendSmsCode() {
      if (!this.canSendCode) return;

      this.loading = true;
      try {
        // TODO: 替换为你后端的短信发送接口
        // await sendSmsApi({ phone: this.form.phone, slider_token: this.form.sliderToken });
        // 调用真实的后端接口，传递手机号和滑块 token
        await toSendSms({
          phone: this.form.phone,
          slider_token: this.form.sliderToken,
        });
        this.$message.success("验证码发送成功（请留意手机短信）");
        this.startCountdown();
      } catch (error) {
        this.$message.error(error.message || "发送失败，请稍后重试");
      } finally {
        this.loading = false;
      }
    },

    // 开启倒计时
    startCountdown() {
      this.countdown = 60;
      if (this.timer) clearInterval(this.timer);
      this.timer = setInterval(() => {
        this.countdown--;
        if (this.countdown <= 0) {
          clearInterval(this.timer);
          this.timer = null;
        }
      }, 1000);
    },

    // 登录提交
    handleLogin() {
      this.$refs.loginForm.validate((valid) => {
        if (valid) {
          if (!this.isPassed) {
            this.$message.error("请先完成滑块验证");
            return;
          }

          this.loading = true;

          // TODO: 替换为你实际的 Vuex 手机号登录 Action
          this.$store
            .dispatch("LoginModule/phoneLogin", {
              loginData: {
                phone: this.form.phone,
                code: this.form.code,
                remember: this.form.remember,
                slider_token: this.form.sliderToken,
              },
              router: this.$router,
              message: this.$message,
            })
            .catch(() => {
              this.$refs.slider?.resetSlider();
              this.form.sliderToken = "";
              this.isPassed = false;
            });
        }
      });
    },

    router_path(path) {
      this.$router.push(path);
    },
  },
  beforeDestroy() {
    if (this.timer) clearInterval(this.timer);
  },
};
</script>

<style lang="less" scoped>
// ================= 继承你的原有样式 =================
.loginform {
  height: 100%;
  .el-header {
    text-align: center;
    line-height: 60px;
  }
  .el-footer {
    color: #909399;
    text-align: center;
    line-height: 30px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .el-main {
    display: flex;
    justify-content: center;
    .form {
      width: 450px;
      .login_form {
        margin-top: 25px;
      }
      .login_form.light-mode {
        ::v-deep(.el-form-item__label) {
          color: white;
        }
      }
      .login_form.dark-mode {
        ::v-deep(.el-form-item__label) {
          color: #303133;
        }
      }

      .remember_me {
        display: flex;
        justify-content: space-between;
        align-items: center; /* 保证整体垂直居中 */
        height: 32px; /* 锁定高度，避免高度塌陷 */
        margin-top: 10px;

        .remember_me_left {
          display: flex;
          align-items: center;
          height: 100%;

          /* 强制清除 checkbox 的默认上下 margin，确保绝对居中 */
          ::v-deep .el-checkbox {
            display: flex;
            align-items: center;
            margin-bottom: 0;
            height: 100%;
          }
          ::v-deep .el-checkbox__label {
            line-height: 1;
          }
        }

        .remember_me_right {
          display: flex;
          align-items: center;
          height: 100%;

          /* 清除 link 的基线偏移 */
          ::v-deep .el-link {
            vertical-align: middle;
            display: inline-flex;
            align-items: center;
          }

          /* 分割线强制垂直居中，左右间距微调 */
          ::v-deep .el-divider--vertical {
            margin: 0 10px;
            vertical-align: middle;
            height: 1em;
          }
        }
      }
      .loginbutton {
        margin-top: 25px;
        width: 100%;
      }
      .divider-light-mode .el-divider__text {
        position: absolute;
        padding: 0 10px;
        font-weight: 500;
        color: #909399;
        font-size: 13px;
        background-color: #000000;
      }
      .divider-dark-mode .el-divider__text {
        position: absolute;
        padding: 0 10px;
        font-weight: 500;
        color: #909399;
        font-size: 13px;
      }

      .social-login-container {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        justify-content: center;
        align-items: center;
      }
      .social-btn {
        width: 20px;
        height: 30px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        cursor: pointer;
        transition: all 0.2s ease;
      }
      .social-btn.ghost2 {
        background: transparent;
        border: none;
        color: #303133;
      }
      .social-btn.ghost {
        background: transparent;
        border: none;
        color: white;
      }
      .social-btn.ghost:hover,
      .social-btn.ghost2:hover {
        color: #409eff;
      }
    }
  }
}

// ================= 新增的验证码样式 =================
.code-wrapper {
  display: flex;
  gap: 10px;
  width: 100%;

  .el-input {
    flex: 1;
  }

  .send-code-btn {
    width: 120px;
    padding: 0;
  }
}
</style>
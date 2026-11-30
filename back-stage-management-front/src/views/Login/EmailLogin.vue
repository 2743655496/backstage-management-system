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
          邮箱账号登录
        </p>

        <el-form
          ref="loginForm"
          :rules="rules"
          :model="form"
          :label-width="$t('login.label_width')"
          class="login_form"
          :class="!isLightOn ? 'light-mode' : 'dark-mode'"
        >
          <!-- 邮箱 -->
          <el-form-item label="邮箱" prop="email">
            <el-input
              v-model="form.email"
              placeholder="请输入邮箱地址"
              clearable
              @keyup.enter.native="handleLogin"
            ></el-input>
          </el-form-item>

          <!-- 密码 -->
          <el-form-item label="密码" prop="password">
            <el-input
              v-model="form.password"
              placeholder="请输入密码"
              show-password
              @keyup.enter.native="handleLogin"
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
            <!-- 返回账号密码登录 -->
            <el-link
              :underline="false"
              type="primary"
              @click="router_path('/auth/login')"
              >账号密码登录</el-link
            >
            <el-divider direction="vertical"></el-divider>
            <!-- 忘记密码 -->
            <el-link
              :underline="false"
              type="primary"
              @click="router_path('/auth/forget')"
              >{{ $t("login.foget_pwd") }}</el-link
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
import { toslider_verify } from "@/api/modules/login.js"; // 引入滑块验证 API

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
  },
  data() {
    return {
      isPassed: false,
      loading: false,
      form: {
        remember: false,
        email: "",
        password: "",
        sliderToken: "",
      },
      // 自定义邮箱校验规则
      rules: {
        email: [
          { required: true, message: "请输入邮箱地址", trigger: "blur" },
          {
            pattern: /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/,
            message: "请输入正确的邮箱格式",
            trigger: "blur",
          },
        ],
        password: [
          { required: true, message: "请输入密码", trigger: "blur" },
          { min: 6, message: "密码长度不能少于6位", trigger: "blur" },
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

    // 登录提交
    handleLogin() {
      this.$refs.loginForm.validate((valid) => {
        if (valid) {
          if (!this.isPassed || !this.form.sliderToken) {
            this.$message.error("请先完成滑块验证");
            return;
          }

          this.loading = true;
          const loginData = {
            email: this.form.email,
            password: this.form.password,
            slider_token: this.form.sliderToken,
            remember: this.form.remember,
          };

          // TODO: 替换为你实际的 Vuex 邮箱登录 Action
          // 假设你后端有专门的邮箱登录接口，或者复用账号密码登录接口（后端识别是邮箱即可）
          console.log("提交的邮箱登录数据:", loginData);

          /*
          this.$store
            .dispatch("LoginModule/emailLogin", { 
              loginData, 
              router: this.$router, 
              message: this.$message 
            })
            .then(() => {
              this.$router.push("/");
            })
            .catch(() => {
              this.$refs.slider?.resetSlider();
              this.form.sliderToken = "";
              this.isPassed = false;
            })
            .finally(() => {
              this.loading = false;
            });
          */

          // 临时模拟 1 秒后关闭 loading
          setTimeout(() => {
            this.loading = false;
          }, 1000);
        }
      });
    },

    router_path(path) {
      this.$router.push(path);
    },
  },
};
</script>

<style lang="less" scoped>
// ================= 继承原有的统一主题样式 =================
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
        align-items: center; /* 保证外层 flex 子元素垂直居中 */
        height: 32px; /* 建议给一个固定高度，避免高度塌陷导致对齐不准 */

        .remember_me_left {
          display: flex;
          align-items: center;
          height: 100%;
        }

        .remember_me_right {
          display: flex;
          align-items: center;
          height: 100%;
        }

        /* 强制清除 checkbox 的默认上下 margin，确保绝对居中 */
        ::v-deep .el-checkbox {
          display: flex;
          align-items: center;
          margin-bottom: 0;
          height: 100%;
        }

        /* 清除 link 的基线偏移 */
        ::v-deep .el-link {
          vertical-align: middle;
          display: inline-flex;
          align-items: center;
        }

        /* 如果你的分割线偏上，也给它拉平 */
        ::v-deep .el-divider--vertical {
          margin: 0 10px;
          vertical-align: middle;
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
</style>
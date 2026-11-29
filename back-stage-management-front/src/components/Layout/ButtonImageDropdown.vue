<template>
  <div>
    <div class="icon-dropdown" ref="dropdown">
      <!-- 图标按钮 -->
      <button class="circle-btn" @click.stop="handleIconClick">
        <img
          :src="user.avatar ? user.avatar : require('@/assets/images/horse.png')"
          alt="用户头像"
        />
      </button>

      <!-- 下拉菜单带动画 -->
      <transition name="fade-slide">
        <div v-if="isOpen" class="user-dropdown">
          <div class="profile-header">
            <img
              :src="user.avatar ? user.avatar : require('@/assets/images/horse.png')"
              alt="avatar"
              class="avatar"
            />

            <div class="info">
              <div class="name">{{ user.name }}</div>
              <div class="email">{{ user.email }}</div>
              <span v-if="user.isPro" class="badge">Pro</span>
            </div>
          </div>

          <ul class="menu">
            <li
              @click="goToDocs"
              style="display: flex; align-items: center; gap: 5px"
            >
              <span>📄</span> <span>文档</span>
            </li>
            <li
              @click="goToGitee"
              style="display: flex; align-items: center; gap: 5px"
            >
              <svg
                class="icon"
                aria-hidden="true"
                style="width: 12px; height: 12px; margin-left: 2.4"
              >
                <use xlink:href="#icon-GITEE"></use>
              </svg>
              <span>Gitee</span>
            </li>
            <li
              @click="goToGithub"
              style="display: flex; align-items: center; gap: 5px"
            >
              <svg t="1794994722901" class="icon"  style="width: 12px; height: 12px; margin-left: 2.4" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg" p-id="4984" width="12" height="12"><path d="M512 85.333333C276.266667 85.333333 85.333333 276.266667 85.333333 512a426.410667 426.410667 0 0 0 291.754667 404.821333c21.333333 3.712 29.312-9.088 29.312-20.309333 0-10.112-0.554667-43.690667-0.554667-79.445333-107.178667 19.754667-134.912-26.112-143.445333-50.133334-4.821333-12.288-25.6-50.133333-43.733333-60.288-14.933333-7.978667-36.266667-27.733333-0.554667-28.245333 33.621333-0.554667 57.6 30.933333 65.621333 43.733333 38.4 64.512 99.754667 46.378667 124.245334 35.2 3.754667-27.733333 14.933333-46.378667 27.221333-57.045333-94.933333-10.666667-194.133333-47.488-194.133333-210.688 0-46.421333 16.512-84.778667 43.733333-114.688-4.266667-10.666667-19.2-54.4 4.266667-113.066667 0 0 35.712-11.178667 117.333333 43.776a395.946667 395.946667 0 0 1 106.666667-14.421333c36.266667 0 72.533333 4.778667 106.666666 14.378667 81.578667-55.466667 117.333333-43.690667 117.333334-43.690667 23.466667 58.666667 8.533333 102.4 4.266666 113.066667 27.178667 29.866667 43.733333 67.712 43.733334 114.645333 0 163.754667-99.712 200.021333-194.645334 210.688 15.445333 13.312 28.8 38.912 28.8 78.933333 0 57.045333-0.554667 102.912-0.554666 117.333334 0 11.178667 8.021333 24.490667 29.354666 20.224A427.349333 427.349333 0 0 0 938.666667 512c0-235.733333-190.933333-426.666667-426.666667-426.666667z" fill="#000000" p-id="4985"></path></svg>
              <span>GitHub</span>
            </li>
            <li
              @click="goToHelp"
              style="display: flex; align-items: center; gap: 5px"
            >
              <span>❓</span> <span>问题 & 帮助</span>
            </li>
            <li
              @click="lockScreen"
              style="
                display: flex;
                justify-content: space-between;
                align-items: center;
              "
            >
              <div style="display: flex; align-items: center; gap: 5px">
                <span>🔒</span> <span>锁定屏幕</span>
              </div>
              <span
                class="shortcut"
                style="display: flex; align-items: center; gap: 7.6px"
                ><span>Alt</span><span>L</span></span
              >
            </li>
            <li
              @click="logoutdialogVisible = true"
              style="
                display: flex;
                justify-content: space-between;
                align-items: center;
              "
            >
              <div style="display: flex; align-items: center; gap: 5px">
                <svg
                  class="icon"
                  aria-hidden="true"
                  style="width: 12px; height: 12px; margin-left: 2.3"
                >
                  <use xlink:href="#icon-tuichudenglu"></use></svg
                ><span> 退出登录</span>
              </div>
              <span
                class="shortcut"
                style="display: flex; align-items: center; gap: 5px"
                ><span>Alt</span><span>Q</span></span
              >
            </li>
          </ul>
        </div>
      </transition>
    </div>
    <el-dialog
      title="提示"
      :visible.sync="logoutdialogVisible"
      width="30%"
      append-to-body
    >
      <span>是否退出登录？</span>
      <span slot="footer" class="dialog-footer">
        <el-button @click="logoutdialogVisible = false">取 消</el-button>
        <el-button type="primary" @click="logout">确 定</el-button>
      </span>
    </el-dialog>
  </div>
</template>

<script>
import { mapGetters, mapActions } from "vuex";

export default {
  name: "IconDropdown",
  computed: {
    ...mapGetters("LoginModule", ["username", "email", "avatar"]),
    user() {
      return {
        name: this.username,
        email: this.email,
        avatar: this.avatar,
        isPro: true, // 可根据业务逻辑判断是否为 Pro 用户
      };
    },
  },
  data() {
    return {
      logoutdialogVisible: false,
      isOpen: false,
    };
  },
  mounted() {
    window.addEventListener("blur", this.closeDropdown);
    window.addEventListener("keydown", this.handleKeydown);
  },
  beforeDestroy() {
    window.removeEventListener("blur", this.closeDropdown);
    window.removeEventListener("keydown", this.handleKeydown);
  },

  methods: {
    // 模块 actions
    ...mapActions("LockModule", ["setShowSetPassword"]),
    handleKeydown(event) {
      // 检查是否按下 Alt + Q
      if (event.altKey && event.key.toLowerCase() === "q") {
        event.preventDefault(); // 阻止默认行为（可选）
        this.logoutdialogVisible = true;
      }
    },
    handleIconClick() {
      this.isOpen = true;
      setTimeout(() => {
        document.addEventListener("click", this.handleClickOutside, true);
      }, 0);
    },
    closeDropdown() {
      this.isOpen = false;
      document.removeEventListener("click", this.handleClickOutside, true);
    },
    handleClickOutside(event) {
      if (!this.$refs.dropdown.contains(event.target)) {
        this.closeDropdown();
      }
    },
    goToDocs() {
      this.$message.warning("此功能暂未开发，等待更新");
      // this.$router.push("/docs");
      this.closeDropdown();
    },
    goToGithub() {
      window.open("https://github.com/2743655496/backstage-management-system", "_blank");
      this.closeDropdown();
    },
    goToGitee() {
      window.open("https://gitee.com/in-the-end-of-the-dream/back-stage-management?source=header_my_projects", "_blank");
      this.closeDropdown();
    },
    goToHelp() {
      this.$message.warning("此功能暂未开发，等待更新");
      // this.$router.push("/help");
      this.closeDropdown();
    },
    lockScreen() {
      this.setShowSetPassword(true);
      console.log("锁定屏幕");
      this.closeDropdown();
    },
    logout() {
      this.$store.dispatch("LoginModule/logout", {
        router: this.$router,
        message: this.$message,
      });
      this.closeDropdown;
    },
  },
};
</script>

<style scoped>
::v-deep .el-dialog {
  margin-top: 0 !important;
  top: 40% !important;
  transform: translateY(-50%) !important;
}
.icon-dropdown {
  margin-left: 4px;
  margin-right: 4px;
  position: relative;
  display: inline-block;
}

.circle-btn {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  border: none;
  background-color: #fff;
  cursor: pointer;
}

.circle-btn:hover {
  background-color: #f5f5f5;
}

.circle-btn img {
  width: 24px;
  height: 24px;
  object-fit: cover;
}

.user-dropdown {
  position: absolute;
  margin-top: 8px;
  right: 10px;
  width: 260px;
  background: white;
  border: 1px solid #ccc;
  border-radius: 4px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
  font-family: "Segoe UI", "PingFang SC", sans-serif;
  z-index: 9;
  overflow: hidden;
}

.profile-header {
  display: flex;
  align-items: center;
  padding: 8px;
  border-bottom: 1px solid #eee;
}

.avatar {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  margin-right: 12px;
}

.info {
  flex: 1;
}

.name {
  font-weight: bold;
  font-size: 16px;
}

.email {
  font-size: 13px;
  color: #888;
}

.badge {
  display: inline-block;
  margin-top: 4px;
  padding: 2px 6px;
  background-color: #0078d4;
  color: white;
  font-size: 12px;
  border-radius: 4px;
}

.menu {
  list-style: none;
  margin: 0;
  padding: 0;
}

.menu li {
  padding: 12px 16px;
  cursor: pointer;
  transition: background-color 0.2s ease;
}

.menu li:hover {
  background-color: #f5f5f5;
}

.shortcut {
  float: right;
  color: #aaa;
  font-size: 12px;
}

/* 动画效果 */
.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: all 0.3s ease;
}
.fade-slide-enter,
.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}
</style>

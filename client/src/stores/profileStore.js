import { defineStore } from "pinia";
import { ref, onBeforeMount } from "vue";
import axios from "axios";
import Cookies from "js-cookie";

const useProfileStore = defineStore("profileStore", () => {
  const isAuthenticated = ref(false);
  const userName = ref(null);
  const userId = ref(null);
  const isSuperuser = ref(false);
  const role = ref(null);
  const totpActivated = ref(false);
  const totpRemaining = ref(0);

  async function fetchMe() {
    const r = await axios.get("/api/profile/me/");
    axios.defaults.headers.common["X-CSRFToken"] = Cookies.get("csrftoken");
    isAuthenticated.value = r.data.is_authenticated;
    userName.value = r.data.is_authenticated ? r.data.username : null;
    userId.value = r.data.is_authenticated ? r.data.id : null;
    isSuperuser.value = r.data.is_authenticated ? r.data.is_superuser : false;
    role.value = r.data.is_authenticated ? r.data.role : null;
    totpActivated.value = r.data.is_authenticated ? Boolean(r.data.totp_activated) : false;
    totpRemaining.value = r.data.is_authenticated ? (r.data.totp_remaining ?? 0) : 0;
  }

  async function login(username, password) {
    await axios.post("/api/profile/login/", {
      username: username,
      password: password,
    });
    await fetchMe();
  }

  async function logout() {
    await axios.post("/api/profile/logout/");
    await fetchMe();
  }

  onBeforeMount(() => {
    fetchMe();
  });

  return {
    isAuthenticated,
    userName,
    userId,
    isSuperuser,
    role,
    totpActivated,
    totpRemaining,

    fetchMe,
    login,
    logout,
  };
});

export default useProfileStore;
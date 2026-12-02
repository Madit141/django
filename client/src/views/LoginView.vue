<script setup>
import useProfileStore from "@/stores/profileStore";
import { ref } from "vue";
import { useRouter } from "vue-router";

const profileStore = useProfileStore();
const router = useRouter();

const username = ref("");
const password = ref("");
const error = ref("");

async function onLoginClick() {
  error.value = "";
  try {
    await profileStore.login(username.value, password.value);
    router.push("/");
  } catch (e) {
    error.value = "Неверный логин или пароль";
  }
}
</script>

<template>
  <div class="d-flex justify-content-center p-4">
    <form style="width: 350px" @submit.prevent.stop="onLoginClick">
      <h4 class="mb-3">Вход</h4>
      <div v-if="error" class="alert alert-danger">{{ error }}</div>
      <div class="mb-3">
        <label class="form-label">Логин</label>
        <input v-model="username" required type="text" class="form-control" />
      </div>
      <div class="mb-3">
        <label class="form-label">Пароль</label>
        <input v-model="password" required type="password" class="form-control" />
      </div>
      <button class="btn btn-primary w-100">Войти</button>
    </form>
  </div>
</template>

<style scoped></style>
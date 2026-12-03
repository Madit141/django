<script setup>
import useProfileStore from "@/stores/profileStore";
import { storeToRefs } from "pinia";
import { useRouter } from "vue-router";

const profileStore = useProfileStore();
const router = useRouter();
const { isAuthenticated, userName } = storeToRefs(profileStore);

async function onLogoutButtonClick() {
  await profileStore.logout();
  router.push("/login");
}
</script>

<template>
  <div class="container">
    <nav class="navbar navbar-expand-lg bg-body-tertiary">
      <div class="container-fluid">
        <a class="navbar-brand" href="#">Маркетплейс</a>
        <button
          class="navbar-toggler"
          type="button"
          data-bs-toggle="collapse"
          data-bs-target="#navbarNav"
          aria-controls="navbarNav"
          aria-expanded="false"
          aria-label="Toggle navigation"
        >
          <span class="navbar-toggler-icon"></span>
        </button>
        <div class="collapse navbar-collapse justify-content-between" id="navbarNav">
          <ul class="navbar-nav">
            <template v-if="isAuthenticated">
              <li class="nav-item">
                <router-link class="nav-link" to="/">Товары</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/product-types">Типы товаров</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/customers">Покупатели</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/orders">Заказы</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/order-items">Позиции заказов</router-link>
              </li>
              <li class="nav-item">
                <router-link class="nav-link" to="/totp">2FA</router-link>
              </li>
            </template>
            <li class="nav-item" v-if="!isAuthenticated">
              <router-link class="nav-link" to="/login">Вход</router-link>
            </li>
            <li class="nav-item dropdown">
              <a
                class="nav-link dropdown-toggle"
                href="#"
                role="button"
                data-bs-toggle="dropdown"
                aria-expanded="false"
              >
                Пользователь
              </a>
              <ul class="dropdown-menu">
                <li><a class="dropdown-item" href="/admin">Админка</a></li>
              </ul>
            </li>
          </ul>

          <div class="d-flex align-items-center gap-2" v-if="isAuthenticated">
            <span>Авторизован: <strong>{{ userName }}</strong></span>
            <button class="btn btn-outline-danger btn-sm" @click="onLogoutButtonClick">
              Выйти
            </button>
          </div>
        </div>
      </div>
    </nav>

    <div>
      <router-view />
    </div>
  </div>
</template>

<style scoped>
</style>
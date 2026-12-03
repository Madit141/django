<script setup>
import { ref, onBeforeMount } from "vue";
import axios from "axios";
import QrcodeVue from "qrcode.vue";
import { storeToRefs } from "pinia";
import useProfileStore from "@/stores/profileStore";

const profileStore = useProfileStore();
const { totpActivated, totpRemaining } = storeToRefs(profileStore);

const totpUrl = ref("");
const key = ref("");
const statusMessage = ref("");
const isError = ref(false);

async function onGenerateClick() {
  statusMessage.value = "";
  isError.value = false;
  const r = await axios.post("/api/profile/refresh-totp/");
  totpUrl.value = r.data.url;
  await profileStore.fetchMe();
}

async function onCheckClick() {
  statusMessage.value = "";
  isError.value = false;
  try {
    const r = await axios.post("/api/profile/validate-totp/", {
      key: key.value,
    });
    statusMessage.value = `Двойная аутентификация активна (${r.data.expires_in} сек.)`;
    key.value = "";
    await profileStore.fetchMe();
  } catch (e) {
    isError.value = true;
    statusMessage.value = e.response?.data?.detail || "Неверный код";
    await profileStore.fetchMe();
  }
}

onBeforeMount(async () => {
  await profileStore.fetchMe();
});
</script>

<template>
  <div class="p-3" style="max-width: 500px">
    <h4 class="mb-3">Двойная аутентификация (2FA)</h4>

    <div class="alert" :class="totpActivated ? 'alert-success' : 'alert-warning'">
      <span v-if="totpActivated">
        2FA активна (осталось ~{{ totpRemaining }} сек.) — редактирование разрешено.
      </span>
      <span v-else>
        2FA не пройдена или истекла — редактирование заблокировано.
      </span>
    </div>

    <div class="mb-3">
      <button class="btn btn-primary" @click="onGenerateClick">
        Сгенерировать новый QR-код
      </button>
    </div>

    <div v-if="totpUrl" class="mb-4 text-center p-3 border rounded bg-white">
      <p class="text-muted small mb-2">
        Отсканируйте код в Google Authenticator, Яндекс Ключ или Aegis:
      </p>
      <QrcodeVue :value="totpUrl" :size="240" />
    </div>

    <form @submit.prevent.stop="onCheckClick" class="row g-2 align-items-center">
      <div class="col">
        <input
          type="text"
          class="form-control"
          v-model="key"
          placeholder="Введите 6-значный код"
          required
        />
      </div>
      <div class="col-auto">
        <button class="btn btn-success">Подтвердить</button>
      </div>
    </form>

    <div v-if="statusMessage" class="alert mt-3" :class="isError ? 'alert-danger' : 'alert-success'">
      {{ statusMessage }}
    </div>
  </div>
</template>

<style scoped></style>
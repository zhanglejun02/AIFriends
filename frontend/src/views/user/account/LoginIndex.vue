<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { saveTokens } from '@/modules/auth/session'
import MoriAvatar from '@/components/companion/MoriAvatar.vue'

const router = useRouter()
const username = ref('')
const password = ref('')
const error = ref('')
const pending = ref(false)

async function submit() {
  error.value = ''
  pending.value = true
  try {
    const response = await fetch('/api/token/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username: username.value.trim(), password: password.value }),
    })
    const data = await response.json().catch(() => ({}))
    if (!response.ok) {
      error.value = '用户名或密码不对。'
      return
    }
    saveTokens(data)
    router.push({ name: 'homepage-index' })
  } catch {
    error.value = '登录请求没有送到后端。'
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <section class="mx-auto flex max-w-md flex-col px-4 py-12">
    <div class="mb-4 flex items-center gap-3">
      <MoriAvatar size="lg" />
      <p class="text-sm text-base-content/50">mori会把记忆留给你</p>
    </div>
    <h2 class="companion-serif mt-2 text-3xl">回来坐一会儿</h2>
    <p class="mt-3 leading-7 text-base-content/70">登录后，对话和记忆才会留下来。未登录也可以先聊，但不会保存。</p>

    <form class="fieldset mori-panel mt-8 rounded-box p-5" @submit.prevent="submit">
      <label class="label" for="login-username">用户名</label>
      <input id="login-username" v-model="username" type="text" class="input w-full" placeholder="用户名" />

      <label class="label" for="login-password">密码</label>
      <input id="login-password" v-model="password" type="password" class="input w-full" placeholder="密码" />

      <p v-if="error" class="mt-3 text-sm text-error">{{ error }}</p>
      <button class="btn btn-primary mt-4" type="submit" :disabled="pending">登录</button>
      <div class="mt-2 flex justify-end">
        <RouterLink :to="{ name: 'user-account-register-index' }" class="btn btn-sm btn-ghost">
          还没有位置？去注册
        </RouterLink>
      </div>
    </form>
  </section>
</template>

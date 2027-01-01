<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { saveTokens } from '@/modules/auth/session'
import MoriAvatar from '@/components/companion/MoriAvatar.vue'

const router = useRouter()
const username = ref('')
const password = ref('')
const confirm = ref('')
const error = ref('')
const pending = ref(false)

async function submit() {
  error.value = ''
  pending.value = true
  try {
    const response = await fetch('/api/identity/register/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        username: username.value.trim(),
        password: password.value,
        password_confirm: confirm.value,
      }),
    })
    const data = await response.json().catch(() => ({}))
    if (!response.ok) {
      error.value = data.detail || '注册没有成功。'
      return
    }
    saveTokens(data)
    router.push({ name: 'homepage-index' })
  } catch {
    error.value = '注册请求没有送到后端。'
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <section class="mx-auto flex max-w-md flex-col px-4 py-12">
    <div class="mb-4 flex items-center gap-3">
      <MoriAvatar size="lg" />
      <p class="text-sm text-base-content/50">mori想记住你</p>
    </div>
    <h2 class="companion-serif mt-2 text-3xl">给自己登记</h2>
    <p class="mt-3 leading-7 text-base-content/70">注册后就可以把对话和记忆留下来。</p>

    <form class="fieldset mori-panel mt-8 rounded-box p-5" @submit.prevent="submit">
      <label class="label" for="register-username">用户名</label>
      <input id="register-username" v-model="username" type="text" class="input w-full" placeholder="用户名" />

      <label class="label" for="register-password">密码</label>
      <input id="register-password" v-model="password" type="password" class="input w-full" placeholder="至少 8 位" />

      <label class="label" for="register-password-confirm">确认密码</label>
      <input id="register-password-confirm" v-model="confirm" type="password" class="input w-full" placeholder="再输入一次" />

      <p v-if="error" class="mt-3 text-sm text-error">{{ error }}</p>
      <button class="btn btn-primary mt-4" type="submit" :disabled="pending">注册</button>
      <div class="mt-2 flex justify-end">
        <RouterLink :to="{ name: 'user-account-login-index' }" class="btn btn-sm btn-ghost">
          已经有位置？去登录
        </RouterLink>
      </div>
    </form>
  </section>
</template>

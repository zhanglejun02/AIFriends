<script setup>
import { onMounted, ref } from 'vue'
import { apiFetch, isLoggedIn } from '@/modules/auth/session'

const profile = ref({ display_name: '未登录', authenticated: false })

onMounted(async () => {
  if (!isLoggedIn()) return
  const response = await apiFetch('/api/identity/me/')
  if (response.ok) profile.value = await response.json()
})
</script>

<template>
  <section class="mx-auto max-w-3xl px-4 py-8 sm:px-8">
    <p class="text-sm text-base-content/50">IDENTITY</p>
    <h2 class="companion-serif mt-2 text-3xl">你的资料</h2>
    <p class="mt-3 max-w-xl leading-7 text-base-content/70">
      登录后，会话和记忆会绑到这个名字上。阿伴的人设不会被记忆改写。
    </p>

    <div class="mt-8 grid gap-4">
      <article class="rounded-box border border-base-300 bg-base-100 p-5">
        <p class="text-sm text-base-content/50">怎么称呼你</p>
        <p class="mt-2 text-lg">{{ profile.display_name }}</p>
      </article>
      <article class="rounded-box border border-base-300 bg-base-100 p-5">
        <p class="text-sm text-base-content/50">阿伴的人设</p>
        <p class="mt-2 leading-7">平静、具体、记得你在意的事。有副作用的动作会先问你。敏感内容写入长期记忆前也会先问你。</p>
      </article>
    </div>
  </section>
</template>

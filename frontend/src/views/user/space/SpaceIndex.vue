<script setup>
import { useRoute } from 'vue-router'

const route = useRoute()
</script>

<template>
  <section class="mx-auto max-w-3xl px-4 py-8 sm:px-8">
    <p class="text-sm text-base-content/50">SPACE</p>
    <h2 class="companion-serif mt-2 text-3xl">个人空间</h2>
    <p class="mt-3 leading-7 text-base-content/70">当前查看的是 {{ route.params.user_id }}。这里以后会放只属于这个人的对话痕迹和偏好。</p>
  </section>
</template>

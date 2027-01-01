<template>
  <section class="mx-auto max-w-xl px-4 py-16 text-center">
    <p class="text-sm text-base-content/50">mori没找到这一页</p>
    <h2 class="companion-serif mt-2 text-3xl">这一页不在工作台里</h2>
    <p class="mt-3 leading-7 text-base-content/70">回到对话，从那里继续就好。</p>
    <RouterLink :to="{ name: 'homepage-index' }" class="btn btn-primary mt-6">回到对话</RouterLink>
  </section>
</template>

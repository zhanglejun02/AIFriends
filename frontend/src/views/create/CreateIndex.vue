<template>
  <section class="mx-auto max-w-3xl px-4 py-8 sm:px-8">
    <p class="text-sm text-base-content/50">留给自己的纸页</p>
    <h2 class="companion-serif mt-2 text-3xl">随手记</h2>
    <p class="mt-3 max-w-xl leading-7 text-base-content/70">
      这里是普通草稿，不进入长期记忆，也不会被自动学习。想法、待办、还没说完的话可以先放在这里。
    </p>

    <div class="mt-8 rounded-box border border-base-300 bg-base-100 p-5">
      <label class="label" for="note-draft">先写在这里</label>
      <textarea
        id="note-draft"
        class="textarea textarea-bordered min-h-40 w-full bg-base-200/40"
        placeholder="这一页还不会保存。"
        disabled
      ></textarea>
      <p class="mt-3 text-sm text-base-content/55">这一页还不会保存。它不会写入记忆页。</p>
    </div>
  </section>
</template>

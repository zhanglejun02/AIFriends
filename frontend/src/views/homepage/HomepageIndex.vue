<script setup>
import { ref } from 'vue'
import { submitTurn } from '@/modules/agent/client'

const draft = ref('')
const notice = ref('我在这儿。想说什么都可以，这一轮还不会发给模型。')
const pendingMessage = ref('')
const sending = ref(false)

const prompts = [
  '今天有点累，想随便聊聊',
  '帮我理一下这周要做的事',
  '记住我更喜欢简短的回答',
]

async function send() {
  const message = draft.value.trim()
  if (!message || sending.value) {
    return
  }
  sending.value = true
  pendingMessage.value = message
  const result = await submitTurn(message)
  notice.value = result.detail || '对话运行时尚未接通，这条消息没有发给模型。'
  draft.value = ''
  sending.value = false
}

function usePrompt(text) {
  draft.value = text
}
</script>

<template>
  <section class="mx-auto flex min-h-[calc(100vh-4.5rem)] max-w-3xl flex-col px-4 py-8 sm:px-8">
    <div class="mb-8">
      <p class="text-sm text-base-content/50">私人同伴 · 对话还是骨架</p>
      <h2 class="companion-serif mt-2 text-4xl leading-tight">我在这儿。</h2>
      <p class="mt-3 max-w-xl text-base leading-7 text-base-content/70">
        这是你的工作台，不是内容广场。先把想说的话放下，记忆和工具接通之前，我不会假装已经办完。
      </p>
    </div>

    <div class="flex-1 space-y-4">
      <article v-if="pendingMessage" class="rounded-box border border-base-300 bg-base-100 p-5">
        <p class="text-xs tracking-[0.16em] text-base-content/45">你</p>
        <p class="mt-2 leading-7">{{ pendingMessage }}</p>
      </article>
      <article class="rounded-box border border-base-300 bg-base-100 p-5">
        <p class="text-xs tracking-[0.16em] text-base-content/45">阿伴</p>
        <p class="mt-2 leading-7">{{ notice }}</p>
      </article>

      <div class="flex flex-wrap gap-2">
        <button
          v-for="prompt in prompts"
          :key="prompt"
          class="btn btn-sm btn-ghost border border-base-300 bg-base-100"
          type="button"
          @click="usePrompt(prompt)"
        >
          {{ prompt }}
        </button>
      </div>
    </div>

    <form class="sticky bottom-0 mt-8 bg-gradient-to-t from-base-200 via-base-200 to-transparent pb-4 pt-6" @submit.prevent="send">
      <label class="sr-only" for="composer">写下想说的话</label>
      <textarea
        id="composer"
        v-model="draft"
        class="textarea textarea-bordered min-h-28 w-full bg-base-100 text-base leading-7"
        placeholder="写给阿伴…"
      ></textarea>
      <div class="mt-3 flex items-center justify-between gap-3">
        <p class="text-xs text-base-content/50">发送只会询问运行时骨架，不会调用模型。</p>
        <button class="btn btn-primary" type="submit" :disabled="sending || !draft.trim()">
          {{ sending ? '确认中' : '放下这句话' }}
        </button>
      </div>
    </form>
  </section>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { loadAgentStatus, loadSession, submitTurn } from '@/modules/agent/client'
import { isLoggedIn } from '@/modules/auth/session'
import MoriAvatar from '@/components/companion/MoriAvatar.vue'
import deskArt from '@/assets/mori/illustrations/mori-desk.png'
import planIcon from '@/assets/mori/icons/plan.svg'
import noteIcon from '@/assets/mori/icons/note.svg'
import writeIcon from '@/assets/mori/icons/write.svg'
import ideaIcon from '@/assets/mori/icons/idea.svg'
import sunIcon from '@/assets/mori/icons/sun.svg'
import sendIcon from '@/assets/mori/interface/send.svg'

const draft = ref('')
const notice = ref('我是 mori，今天想一起做点什么？')
const turns = ref([])
const sessionId = ref('draft')
const sending = ref(false)
const displayName = ref('')
const route = useRoute()
const router = useRouter()
const loggedIn = computed(() => isLoggedIn())

const greetingName = computed(() => {
  if (!loggedIn.value) return ''
  const name = displayName.value
  if (!name || name === '未登录') return ''
  return name
})

async function restoreSession() {
  const status = await loadAgentStatus()
  displayName.value = status?.user?.display_name || ''
  const saved = route.query.session || sessionStorage.getItem('aifriends_session')
  if (loggedIn.value && saved) {
    const session = await loadSession(saved)
    if (session) {
      sessionId.value = session.session_id
      turns.value = session.turns || []
      sessionStorage.setItem('aifriends_session', session.session_id)
      if (turns.value.length) notice.value = ''
      return
    }
  }
  if (!loggedIn.value) {
    notice.value = '我是 mori，今天想一起做点什么？'
  }
}

const prompts = [
  { text: '帮我规划一下今天', label: '规划今天', icon: planIcon },
  { text: '我想记下今天的感受', label: '记录灵感', icon: noteIcon },
  { text: '帮我把这段话写得更顺', label: '写作润色', icon: writeIcon },
  { text: '给我一点头脑风暴', label: '头脑风暴', icon: ideaIcon },
]

onMounted(restoreSession)
watch(() => route.query.session, restoreSession)

async function send() {
  const message = draft.value.trim()
  if (!message || sending.value) return
  sending.value = true
  turns.value = [...turns.value, { role: 'user', content: message }]
  const result = await submitTurn(message, sessionId.value)
  if (result.persisted && result.session_id) {
    sessionId.value = result.session_id
    sessionStorage.setItem('aifriends_session', result.session_id)
    const session = await loadSession(result.session_id)
    if (session) turns.value = session.turns || turns.value
  }
  if (result.reply) {
    if (!result.persisted) {
      turns.value = [...turns.value, { role: 'assistant', content: result.reply }]
    }
    notice.value = result.persisted ? '这一轮已经留下。' : result.reply
  } else {
    notice.value = result.detail
    if (!result.persisted) {
      turns.value = [...turns.value, { role: 'assistant', content: result.detail }]
    }
  }
  draft.value = ''
  sending.value = false
}

function usePrompt(text) {
  draft.value = text
}

function startFresh() {
  sessionId.value = 'draft'
  sessionStorage.removeItem('aifriends_session')
  turns.value = []
  notice.value = loggedIn.value ? '新的一段对话。今天想一起做点什么？' : '我是 mori，今天想一起做点什么？'
  if (route.query.session) router.replace({ name: 'homepage-index' })
}
</script>

<template>
  <section class="mx-auto flex min-h-[calc(100vh-4.5rem)] w-full max-w-[880px] flex-col px-4 py-6 sm:px-8">
    <div v-if="!turns.length" class="mb-6 text-center">
      <img :src="deskArt" alt="mori 在桌前" class="mx-auto mb-4 w-[min(420px,86%)]" />
      <h2 class="text-4xl font-bold leading-tight text-[var(--mori-ink)]">
        你好<span v-if="greetingName">，<span class="text-[var(--mori-primary)]">{{ greetingName }}</span></span>
        <img :src="sunIcon" alt="" class="ml-2 inline size-7 align-[-4px]" />
      </h2>
      <p class="mt-3 text-[var(--mori-muted)]">{{ notice }}</p>
      <p v-if="!loggedIn" class="mt-2 text-sm text-[var(--mori-muted)]">未登录也可以聊，但刷新后不会留下，也不会写入记忆。</p>
    </div>

    <div v-else class="mb-4 flex items-center justify-between gap-3">
      <div>
        <p class="text-sm text-[var(--mori-muted)]">mori · {{ loggedIn ? '会话会保存' : '未登录，不保存' }}</p>
        <h2 class="text-2xl font-bold">对话</h2>
      </div>
      <button class="btn btn-ghost btn-sm" type="button" @click="startFresh">新对话</button>
    </div>

    <div class="flex-1 space-y-4">
      <article
        v-for="(turn, index) in turns"
        :key="`${turn.role}-${index}`"
        class="flex gap-3"
        :class="turn.role === 'user' ? 'justify-end' : 'justify-start'"
      >
        <MoriAvatar v-if="turn.role !== 'user'" size="sm" />
        <div
          class="max-w-[82%] px-4 py-3 leading-7"
          :class="turn.role === 'user'
            ? 'rounded-[19px] rounded-tr-[5px] bg-[var(--mori-active)]'
            : 'rounded-[19px] rounded-tl-[5px] bg-white'"
        >
          <p class="whitespace-pre-wrap">{{ turn.content }}</p>
        </div>
      </article>
      <p v-if="turns.length && notice && notice !== turns[turns.length - 1]?.content" class="text-sm leading-6 text-[var(--mori-muted)]">
        {{ notice }}
      </p>
    </div>

    <form class="sticky bottom-0 mt-6 bg-gradient-to-t from-[var(--mori-page)] via-[var(--mori-page)] to-transparent pb-3 pt-4" @submit.prevent="send">
      <div class="rounded-[26px] border border-[#d0ddc5] bg-white px-4 py-4 shadow-[0_8px_30px_rgba(68,94,44,0.065),0_2px_6px_rgba(59,85,39,0.035)] focus-within:border-[#89a96d] focus-within:shadow-[0_0_0_3px_rgba(220,236,210,0.7)]">
        <label class="sr-only" for="composer">写下想说的话</label>
        <textarea
          id="composer"
          v-model="draft"
          class="min-h-[74px] w-full resize-none border-0 bg-transparent px-1 text-base leading-7 outline-none"
          placeholder="告诉 mori 你想做的事…"
        ></textarea>
        <div class="mt-2 flex items-center justify-between gap-3">
          <p class="hidden text-xs text-[var(--mori-muted)] sm:block">可以说「记住……」「忘掉……」或「你记得什么」。</p>
          <button
            class="ml-auto grid size-11 place-items-center rounded-full bg-[var(--mori-primary)] disabled:opacity-50"
            type="submit"
            :disabled="sending || !draft.trim()"
            aria-label="发送"
          >
            <img :src="sendIcon" alt="" class="size-5 brightness-0 invert" />
          </button>
        </div>
      </div>

      <div class="mt-4 grid gap-3 sm:grid-cols-2">
        <button
          v-for="prompt in prompts"
          :key="prompt.label"
          class="flex items-center justify-center gap-2 rounded-full border border-[var(--mori-line)] bg-white px-4 py-3 text-[var(--mori-dark)] hover:bg-[var(--mori-rail)]"
          type="button"
          @click="usePrompt(prompt.text)"
        >
          <img :src="prompt.icon" alt="" class="size-5" />
          {{ prompt.label }}
        </button>
      </div>
    </form>
  </section>
</template>

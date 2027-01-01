<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { loadSession, submitTurn } from '@/modules/agent/client'
import { isLoggedIn } from '@/modules/auth/session'
import YiyiAvatar from '@/components/companion/YiyiAvatar.vue'

const draft = ref('')
const notice = ref('我在这儿呀。想说什么都可以。')
const turns = ref([])
const sessionId = ref('draft')
const sending = ref(false)
const route = useRoute()
const router = useRouter()
const loggedIn = computed(() => isLoggedIn())

async function restoreSession() {
  const saved = route.query.session || sessionStorage.getItem('aifriends_session')
  if (loggedIn.value && saved) {
    const session = await loadSession(saved)
    if (session) {
      sessionId.value = session.session_id
      turns.value = session.turns || []
      sessionStorage.setItem('aifriends_session', session.session_id)
      if (turns.value.length) {
        notice.value = ''
      }
      return
    }
  }
  if (!loggedIn.value) {
    notice.value = '未登录也可以聊，但刷新后不会留下，也不会写入记忆。'
  }
}

const prompts = [
  '今天有点累，想随便聊聊',
  '帮我理一下这周要做的事',
  '记住我更喜欢简短的回答',
]

onMounted(restoreSession)
watch(() => route.query.session, restoreSession)

async function send() {
  const message = draft.value.trim()
  if (!message || sending.value) {
    return
  }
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
  notice.value = loggedIn.value ? '新的一段对话。' : '未登录也可以聊，但刷新后不会留下。'
  if (route.query.session) {
    router.replace({ name: 'homepage-index' })
  }
}
</script>

<template>
  <section class="mx-auto flex min-h-[calc(100vh-4.5rem)] max-w-3xl flex-col px-4 py-5 sm:px-8 sm:py-8">
    <div class="mb-8 flex items-start justify-between gap-4">
      <div>
        <div class="flex items-center gap-3">
          <YiyiAvatar size="lg" />
          <div>
            <p class="text-sm text-base-content/50">怡怡 · {{ loggedIn ? '会话会保存' : '未登录，不保存' }}</p>
            <h2 class="companion-serif mt-1 text-3xl leading-tight sm:text-4xl">我在这儿呀。</h2>
          </div>
        </div>
        <p class="mt-3 max-w-xl text-base leading-7 text-base-content/70">
          想说就说。登录后，你的话和你让我记住的事会留下来。模型还没有接通，所以我现在还不能真正聊天。
        </p>
      </div>
      <button class="btn btn-ghost btn-sm" type="button" @click="startFresh">新对话</button>
    </div>

    <div class="flex-1 space-y-4">
      <article
        v-for="(turn, index) in turns"
        :key="`${turn.role}-${index}`"
        class="rounded-box p-5"
        :class="turn.role === 'user' ? 'yiyi-user-card' : 'yiyi-card'"
      >
        <div class="flex items-center gap-2">
          <YiyiAvatar v-if="turn.role !== 'user'" size="sm" />
          <p class="text-xs text-base-content/45">{{ turn.role === 'user' ? '你' : '怡怡' }}</p>
        </div>
        <p class="mt-2 whitespace-pre-wrap leading-7">{{ turn.content }}</p>
      </article>
      <article v-if="!turns.length" class="yiyi-card rounded-box p-5">
        <div class="flex items-center gap-2">
          <YiyiAvatar size="sm" />
          <p class="text-xs text-base-content/45">怡怡</p>
        </div>
        <p class="mt-2 whitespace-pre-wrap leading-7">{{ notice }}</p>
      </article>
      <p v-else-if="notice && notice !== turns[turns.length - 1]?.content" class="text-sm leading-6 text-base-content/60">{{ notice }}</p>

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

    <form class="sticky bottom-0 mt-6 bg-gradient-to-t from-base-200 via-base-200 to-transparent pb-3 pt-4 sm:mt-8 sm:pb-4 sm:pt-6" @submit.prevent="send">
      <label class="sr-only" for="composer">写下想说的话</label>
      <textarea
        id="composer"
        v-model="draft"
        class="textarea textarea-bordered min-h-20 w-full bg-base-100 text-base leading-7 sm:min-h-28"
        placeholder="写给怡怡…"
      ></textarea>
      <div class="mt-3 flex items-center justify-between gap-3">
        <p class="text-xs text-base-content/50">可以说「记住……」「忘掉……」或「你记得什么」。</p>
        <button class="btn btn-primary" type="submit" :disabled="sending || !draft.trim()">
          {{ sending ? '等一下' : '说给怡怡' }}
        </button>
      </div>
    </form>
  </section>
</template>

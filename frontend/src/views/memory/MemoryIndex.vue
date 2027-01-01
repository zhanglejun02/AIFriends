<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { apiFetch, isLoggedIn } from '@/modules/auth/session'

const router = useRouter()
const loggedIn = ref(isLoggedIn())
const memories = ref([])
const settings = ref({ auto_learn: true, recall_enabled: true })
const draft = ref('')
const error = ref('')
const editingId = ref('')
const editingText = ref('')

async function refresh() {
  if (!loggedIn.value) return
  const [listResponse, settingsResponse] = await Promise.all([
    apiFetch('/api/memory/'),
    apiFetch('/api/memory/settings/'),
  ])
  if (listResponse.ok) {
    const data = await listResponse.json()
    memories.value = data.memories || []
  }
  if (settingsResponse.ok) {
    settings.value = await settingsResponse.json()
  }
}

async function addMemory() {
  error.value = ''
  const content = draft.value.trim()
  if (!content) return
  const response = await apiFetch('/api/memory/', {
    method: 'POST',
    body: JSON.stringify({ content, kind: 'fact' }),
  })
  if (!response.ok) {
    error.value = '这条记忆没有写进去。'
    return
  }
  draft.value = ''
  await refresh()
}

async function saveSettings() {
  await apiFetch('/api/memory/settings/', {
    method: 'PATCH',
    body: JSON.stringify(settings.value),
  })
}

async function removeMemory(memoryId) {
  await apiFetch(`/api/memory/${memoryId}/`, { method: 'DELETE' })
  await refresh()
}

async function confirmMemory(memoryId, accept) {
  await apiFetch(`/api/memory/${memoryId}/confirm/`, {
    method: 'POST',
    body: JSON.stringify({ accept }),
  })
  await refresh()
}

function startEdit(item) {
  editingId.value = item.memory_id
  editingText.value = item.content
}

async function saveEdit() {
  await apiFetch(`/api/memory/${editingId.value}/`, {
    method: 'PATCH',
    body: JSON.stringify({ content: editingText.value }),
  })
  editingId.value = ''
  await refresh()
}

async function toggleFlag(item, field) {
  await apiFetch(`/api/memory/${item.memory_id}/`, {
    method: 'PATCH',
    body: JSON.stringify({ [field]: !item[field] }),
  })
  await refresh()
}

function openSource(item) {
  if (!item.session_id) return
  sessionStorage.setItem('aifriends_session', item.session_id)
  router.push({ name: 'homepage-index', query: { session: item.session_id } })
}

async function exportAll() {
  const response = await apiFetch('/api/memory/export/')
  if (!response.ok) return
  const blob = await response.blob()
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = 'aifriends-export.zip'
  link.click()
  URL.revokeObjectURL(url)
}

onMounted(refresh)
</script>

<template>
  <section class="mx-auto max-w-3xl px-4 py-8 sm:px-8">
    <p class="text-sm text-base-content/50">MEMORY</p>
    <h2 class="companion-serif mt-2 text-3xl">记忆</h2>
    <p class="mt-3 max-w-xl leading-7 text-base-content/70">
      会话里刚说过的话，和值得长期留下的事实，分开存放。删除一条记忆后，出处原文不再被检索，你打开那段聊天仍能看见。
    </p>

    <div v-if="!loggedIn" class="mt-8 rounded-box border border-base-300 bg-base-100 p-5">
      <p>登录后才能查看和管理记忆。</p>
      <RouterLink :to="{ name: 'user-account-login-index' }" class="btn btn-primary btn-sm mt-4">去登录</RouterLink>
    </div>

    <div v-else class="mt-8 space-y-4">
      <article class="rounded-box border border-base-300 bg-base-100 p-5">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <h3 class="font-medium">学习与召回</h3>
          <button class="btn btn-sm btn-ghost" type="button" @click="exportAll">一键导出</button>
        </div>
        <label class="mt-4 flex items-center gap-3 text-sm">
          <input v-model="settings.auto_learn" type="checkbox" class="toggle toggle-sm" @change="saveSettings" />
          自动学习。模型接通后才会从对话里抽取；现在可以先改这个开关。
        </label>
        <label class="mt-3 flex items-center gap-3 text-sm">
          <input v-model="settings.recall_enabled" type="checkbox" class="toggle toggle-sm" @change="saveSettings" />
          回复时使用长期记忆
        </label>
      </article>

      <article class="rounded-box border border-base-300 bg-base-100 p-5">
        <h3 class="font-medium">亲手记下</h3>
        <textarea v-model="draft" class="textarea textarea-bordered mt-3 min-h-24 w-full" placeholder="例如：喜欢简短的回答"></textarea>
        <p v-if="error" class="mt-2 text-sm text-error">{{ error }}</p>
        <button class="btn btn-primary btn-sm mt-3" type="button" @click="addMemory">保存</button>
      </article>

      <article
        v-for="item in memories"
        :key="item.memory_id"
        class="rounded-box border border-base-300 bg-base-100 p-5"
      >
        <div class="flex items-center justify-between gap-3">
          <p class="text-xs tracking-[0.16em] text-base-content/45">{{ item.kind }} · {{ item.status }} · {{ item.source }}</p>
          <span v-if="item.sensitivity === 'sensitive'" class="badge badge-warning badge-sm">敏感</span>
        </div>
        <div v-if="editingId === item.memory_id" class="mt-3">
          <textarea v-model="editingText" class="textarea textarea-bordered min-h-20 w-full"></textarea>
          <button class="btn btn-primary btn-sm mt-2" type="button" @click="saveEdit">保存修改</button>
        </div>
        <p v-else class="mt-2 leading-7">{{ item.content }}</p>
        <p class="mt-2 text-xs text-base-content/50">{{ item.created_at }}</p>
        <p v-if="item.session_id" class="mt-1 text-xs text-base-content/50">
          出处会话仍可打开。若这条已从检索排除，聊天原文还在。
        </p>
        <div class="mt-3 flex flex-wrap gap-2">
          <button v-if="item.status === 'pending'" class="btn btn-sm btn-primary" type="button" @click="confirmMemory(item.memory_id, true)">确认写入</button>
          <button v-if="item.status === 'pending'" class="btn btn-sm btn-ghost" type="button" @click="confirmMemory(item.memory_id, false)">不记</button>
          <button class="btn btn-sm btn-ghost" type="button" @click="startEdit(item)">修改</button>
          <button class="btn btn-sm btn-ghost" type="button" @click="toggleFlag(item, 'pinned')">{{ item.pinned ? '取消钉住' : '钉住' }}</button>
          <button class="btn btn-sm btn-ghost" type="button" @click="toggleFlag(item, 'do_not_mention')">{{ item.do_not_mention ? '允许提起' : '不要主动提起' }}</button>
          <button v-if="item.session_id" class="btn btn-sm btn-ghost" type="button" @click="openSource(item)">看出处</button>
          <button class="btn btn-sm btn-ghost" type="button" @click="removeMemory(item.memory_id)">删除</button>
        </div>
      </article>
    </div>
  </section>
</template>

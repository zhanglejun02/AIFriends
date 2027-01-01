<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import lockup from '@/assets/mori/logo/mori-lockup.svg'
import symbol from '@/assets/mori/logo/mori-symbol.svg'
import menuIcon from '@/assets/mori/interface/menu.svg'
import chatIcon from '@/assets/mori/interface/chat.svg'
import memoryIcon from '@/assets/mori/interface/memory.svg'
import noteIcon from '@/assets/mori/icons/note.svg'
import toolsIcon from '@/assets/mori/interface/tools.svg'
import leafIcon from '@/assets/mori/interface/leaf.svg'
import cupIcon from '@/assets/mori/icons/cup.svg'
import { loadAgentStatus, loadSessions } from '@/modules/agent/client'
import { clearTokens, isLoggedIn } from '@/modules/auth/session'

const route = useRoute()
const router = useRouter()
const status = ref(null)
const sessions = ref([])
const loggedIn = ref(isLoggedIn())

const navItems = [
  { name: 'homepage-index', label: '对话', icon: chatIcon },
  { name: 'friend-index', label: '身边的人', icon: leafIcon },
  { name: 'create-index', label: '随手记', icon: noteIcon },
  { name: 'memory-index', label: '记忆', icon: memoryIcon },
  { name: 'tools-index', label: '能力', icon: toolsIcon },
]

function closeDrawer() {
  const drawer = document.getElementById('workspace-drawer')
  if (drawer) drawer.checked = false
}

watch(() => route.fullPath, closeDrawer)

const pageTitle = computed(() => {
  const titles = {
    'homepage-index': '对话',
    'friend-index': '身边的人',
    'create-index': '随手记',
    'memory-index': '记忆',
    'tools-index': '能力与许可',
    'user-account-login-index': '登录',
    'user-account-register-index': '注册',
    'user-space-index': '个人空间',
    'user-profile-index': '你的资料',
    '404': '没有这一页',
    'not-found': '没有这一页',
  }
  return titles[route.name] || 'mori'
})

async function refreshShell() {
  loggedIn.value = isLoggedIn()
  status.value = await loadAgentStatus()
  sessions.value = loggedIn.value ? await loadSessions() : []
}

function logout() {
  clearTokens()
  sessionStorage.removeItem('aifriends_session')
  refreshShell()
  router.push({ name: 'homepage-index' })
}

function openSession(sessionId) {
  sessionStorage.setItem('aifriends_session', sessionId)
  closeDrawer()
  router.push({ name: 'homepage-index', query: { session: sessionId } })
}

onMounted(refreshShell)
watch(() => route.fullPath, refreshShell)
</script>

<template>
  <div class="drawer lg:drawer-open min-h-screen bg-[var(--mori-page)] text-[var(--mori-ink)]">
    <input id="workspace-drawer" type="checkbox" class="drawer-toggle" />
    <div class="drawer-content flex min-h-screen flex-col">
      <header class="flex items-center justify-between gap-3 border-b border-[var(--mori-line)] bg-[var(--mori-page)]/95 px-4 py-3">
        <div class="flex items-center gap-3">
          <label for="workspace-drawer" class="btn btn-square btn-ghost lg:hidden" aria-label="打开侧栏">
            <img :src="menuIcon" alt="" class="size-6" />
          </label>
          <RouterLink :to="{ name: 'homepage-index' }" class="flex items-center lg:hidden">
            <img :src="lockup" alt="mori" class="h-9 w-auto" />
          </RouterLink>
          <span class="hidden text-sm text-[var(--mori-muted)] sm:inline">{{ pageTitle }}</span>
        </div>
        <div class="flex items-center gap-2">
          <button v-if="loggedIn" class="btn btn-ghost btn-sm" type="button" @click="logout">退出</button>
          <RouterLink v-else :to="{ name: 'user-account-login-index' }" class="btn btn-primary btn-sm">
            登录
          </RouterLink>
          <RouterLink
            :to="{ name: 'user-profile-index' }"
            class="grid size-10 place-items-center rounded-full border border-[#dee8cf] bg-[#ecf3da]"
            aria-label="打开资料"
          >
            <img :src="loggedIn ? cupIcon : symbol" alt="" class="size-6" />
          </RouterLink>
        </div>
      </header>

      <main class="min-w-0 flex-1 overflow-y-auto">
        <slot />
      </main>
    </div>

    <div class="drawer-side z-40">
      <label for="workspace-drawer" aria-label="关闭侧栏" class="drawer-overlay"></label>
      <aside class="flex min-h-full w-72 flex-col border-r border-[var(--mori-line)] bg-[var(--mori-rail)] px-4 py-5">
        <RouterLink :to="{ name: 'homepage-index' }" class="mb-6 px-2" @click="closeDrawer">
          <img :src="lockup" alt="mori" class="h-10 w-auto" />
        </RouterLink>

        <RouterLink :to="{ name: 'homepage-index' }" class="btn btn-primary mb-5 justify-start" @click="closeDrawer">
          开始一段对话
        </RouterLink>

        <p class="px-2 text-xs tracking-[0.16em] text-[var(--mori-muted)]">工作台</p>
        <nav class="mt-2 flex flex-col gap-1">
          <RouterLink
            v-for="item in navItems"
            :key="item.name"
            :to="{ name: item.name }"
            class="flex items-center gap-3 rounded-xl px-3 py-3 text-[var(--mori-ink)] hover:bg-[var(--mori-active)]"
            :aria-current="route.name === item.name ? 'page' : undefined"
            :class="route.name === item.name ? 'bg-[var(--mori-active)] font-bold text-[var(--mori-dark)]' : ''"
            @click="closeDrawer"
          >
            <img :src="item.icon" alt="" class="size-5" />
            <span>{{ item.label }}</span>
          </RouterLink>
        </nav>

        <div class="mt-6 rounded-[18px] border border-dashed border-[var(--mori-line)] bg-white/70 p-3">
          <p class="text-xs tracking-[0.16em] text-[var(--mori-muted)]">最近对话</p>
          <p v-if="!loggedIn" class="mt-2 text-sm leading-6 text-[var(--mori-muted)]">登录后才会列出保存的会话。</p>
          <p v-else-if="!sessions.length" class="mt-2 text-sm leading-6 text-[var(--mori-muted)]">还没有保存的会话。</p>
          <button
            v-for="item in sessions"
            :key="item.session_id"
            class="btn btn-ghost btn-sm mt-2 w-full justify-start"
            type="button"
            @click="openSession(item.session_id)"
          >
            {{ item.title }}
          </button>
        </div>

        <div class="mt-auto space-y-1 pt-6">
          <p class="px-2 text-xs leading-5 text-[var(--mori-muted)]">
            {{ status?.persona?.style || '安静，记得你在意的事。' }}
          </p>
          <RouterLink :to="{ name: 'user-space-index', params: { user_id: 'me' } }" class="btn btn-ghost btn-sm w-full justify-start">
            个人空间
          </RouterLink>
          <RouterLink :to="{ name: 'user-account-register-index' }" class="btn btn-ghost btn-sm w-full justify-start">
            注册
          </RouterLink>
        </div>
      </aside>
    </div>
  </div>
</template>

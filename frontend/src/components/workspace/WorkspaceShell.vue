<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import MenuIcon from '@/components/navbar/icons/MenuIcon.vue'
import HomepageIcon from '@/components/navbar/icons/HomepageIcon.vue'
import FriendIcon from '@/components/navbar/icons/FriendIcon.vue'
import CreateIcon from '@/components/navbar/icons/CreateIcon.vue'
import MemoryIcon from '@/components/navbar/icons/MemoryIcon.vue'
import ToolsIcon from '@/components/navbar/icons/ToolsIcon.vue'
import YiyiAvatar from '@/components/companion/YiyiAvatar.vue'
import { loadAgentStatus, loadSessions } from '@/modules/agent/client'
import { clearTokens, isLoggedIn } from '@/modules/auth/session'
import { useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()
const status = ref(null)
const sessions = ref([])
const contextOpen = ref(false)
const loggedIn = ref(isLoggedIn())

const moduleLabels = {
  identity: '身份',
  conversation: '对话',
  memory: '记忆',
  tools: '工具',
  permissions: '许可',
  agent: '运行时',
}

const navItems = [
  { name: 'homepage-index', label: '对话', tip: '对话', icon: HomepageIcon },
  { name: 'friend-index', label: '身边的人', tip: '身边的人', icon: FriendIcon },
  { name: 'create-index', label: '随手记', tip: '随手记', icon: CreateIcon },
  { name: 'memory-index', label: '记忆', tip: '记忆', icon: MemoryIcon },
  { name: 'tools-index', label: '能力', tip: '能力', icon: ToolsIcon },
]

function closeDrawer() {
  const drawer = document.getElementById('workspace-drawer')
  if (drawer) {
    drawer.checked = false
  }
  contextOpen.value = false
}

watch(() => route.fullPath, closeDrawer)

const pageTitle = computed(() => {
  const titles = {
    'homepage-index': '对话',
    'friend-index': '身边的人',
    'create-index': '随手记',
    'memory-index': '记忆',
    'tools-index': '能力与许可',
    'user-account-login-index': '回来坐一会儿',
    'user-account-register-index': '给自己留一个位置',
    'user-space-index': '个人空间',
    'user-profile-index': '你的资料',
    '404': '没有这一页',
    'not-found': '没有这一页',
  }
  return titles[route.name] || '怡怡'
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
  <div class="drawer lg:drawer-open min-h-screen bg-base-200">
    <input id="workspace-drawer" type="checkbox" class="drawer-toggle" />
    <div class="drawer-content flex min-h-screen flex-col">
      <header class="flex items-center justify-between gap-3 border-b border-base-300 bg-base-100/90 px-4 py-3 backdrop-blur">
        <div class="flex items-center gap-2">
          <label for="workspace-drawer" class="btn btn-square btn-ghost lg:hidden" aria-label="打开侧栏">
            <MenuIcon />
          </label>
          <YiyiAvatar size="sm" />
          <div>
            <p class="text-xs text-base-content/50">怡怡在这儿</p>
            <h1 class="companion-serif text-xl leading-tight">{{ pageTitle }}</h1>
          </div>
        </div>
        <div class="flex items-center gap-2">
          <button class="btn btn-ghost btn-sm xl:hidden" type="button" @click="contextOpen = !contextOpen">
            此刻
          </button>
          <RouterLink :to="{ name: 'user-profile-index' }" class="btn btn-ghost btn-sm hidden sm:inline-flex">
            资料
          </RouterLink>
          <button v-if="loggedIn" class="btn btn-ghost btn-sm" type="button" @click="logout">退出</button>
          <RouterLink v-else :to="{ name: 'user-account-login-index' }" class="btn btn-primary btn-sm">
            登录
          </RouterLink>
        </div>
      </header>

      <div class="flex min-h-0 flex-1">
        <main class="min-w-0 flex-1 overflow-y-auto">
          <slot />
        </main>

        <aside
          class="w-80 shrink-0 border-l border-base-300 bg-base-100 p-5 xl:block"
          :class="contextOpen ? 'fixed inset-y-0 right-0 z-30 block shadow-xl xl:static xl:shadow-none' : 'hidden'"
        >
          <div class="mb-4 flex items-center justify-between xl:hidden">
            <p class="font-medium">此刻</p>
            <button class="btn btn-ghost btn-sm" type="button" @click="contextOpen = false">关闭</button>
          </div>
          <div class="flex items-center gap-3">
            <YiyiAvatar size="lg" />
            <div>
              <p class="text-xs text-base-content/45">你的小同伴</p>
              <h2 class="companion-serif mt-1 text-2xl">{{ status?.persona?.name || '怡怡' }}</h2>
            </div>
          </div>
          <p class="mt-3 text-sm leading-6 text-base-content/70">
            {{ status?.persona?.style || '软软的，有点小脾气，记得你在意的事。' }}
          </p>

          <div class="mt-6 space-y-3">
            <div
              v-for="item in status?.modules || []"
              :key="item.module"
              class="rounded-box border border-base-300 bg-base-200/70 p-3"
            >
              <div class="flex items-center justify-between gap-2">
                <p class="text-sm font-medium">{{ moduleLabels[item.module] || item.module }}</p>
                <span class="badge badge-ghost badge-sm">{{ item.ready ? '可用' : '未接通' }}</span>
              </div>
              <p class="mt-1 text-xs leading-5 text-base-content/65">{{ item.detail }}</p>
            </div>
          </div>
        </aside>
      </div>
    </div>

    <div class="drawer-side z-40">
      <label for="workspace-drawer" aria-label="关闭侧栏" class="drawer-overlay"></label>
      <aside class="flex min-h-full w-72 flex-col bg-base-100 px-4 py-5">
        <div class="mb-6 flex items-center gap-3 px-2">
          <YiyiAvatar size="md" />
          <div>
            <p class="companion-serif text-lg leading-none">怡怡</p>
            <p class="mt-1 text-xs text-base-content/55">抹茶小包子</p>
          </div>
        </div>

        <RouterLink :to="{ name: 'homepage-index' }" class="btn btn-primary mb-5 justify-start">
          开始一段对话
        </RouterLink>

        <p class="px-2 text-xs tracking-[0.16em] text-base-content/45">工作台</p>
        <ul class="menu mt-2 w-full gap-1 px-0">
          <li v-for="item in navItems" :key="item.name">
            <RouterLink
              :to="{ name: item.name }"
              active-class="menu-active"
              class="rounded-box py-3"
              @click="closeDrawer"
            >
              <component :is="item.icon" />
              <span>{{ item.label }}</span>
            </RouterLink>
          </li>
        </ul>

        <div class="mt-6 rounded-box border border-dashed border-base-300 p-3">
          <p class="text-xs tracking-[0.16em] text-base-content/45">最近对话</p>
          <p v-if="!loggedIn" class="mt-2 text-sm leading-6 text-base-content/65">登录后才会列出保存的会话。</p>
          <p v-else-if="!sessions.length" class="mt-2 text-sm leading-6 text-base-content/65">还没有保存的会话。</p>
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

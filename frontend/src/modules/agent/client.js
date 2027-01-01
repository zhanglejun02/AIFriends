import { apiFetch } from '@/modules/auth/session'

const FALLBACK_STATUS = {
  product: 'AIFriends',
  ready: false,
  stub: true,
  detail: '后端状态暂时读不到。界面仍按当前能确认的状态展示。',
  persona: {
    name: '怡怡',
    role: '私人同伴',
    style: '软软的，有点小脾气，记得你在意的事',
  },
  user: {
    display_name: '未登录',
    authenticated: false,
  },
  modules: [
    { module: 'identity', ready: false, stub: true, detail: '身份状态暂时读不到。' },
    { module: 'conversation', ready: false, stub: true, detail: '会话状态暂时读不到。' },
    { module: 'memory', ready: false, stub: true, detail: '记忆状态暂时读不到。' },
    { module: 'tools', ready: false, stub: true, detail: '工具注册表为空。' },
    { module: 'permissions', ready: false, stub: true, detail: '有副作用的调用会被拒绝。' },
    { module: 'agent', ready: false, stub: true, detail: '模型还没有接通。' },
  ],
  counts: { sessions: 0, memories: 0, tools: 0 },
}

export async function loadAgentStatus() {
  try {
    const response = await apiFetch('/api/agent/status/')
    if (!response.ok) {
      return FALLBACK_STATUS
    }
    return await response.json()
  } catch {
    return FALLBACK_STATUS
  }
}

export async function submitTurn(message, sessionId = 'draft') {
  try {
    const response = await apiFetch('/api/agent/turn/', {
      method: 'POST',
      body: JSON.stringify({ session_id: sessionId || 'draft', message }),
    })
    const data = await response.json().catch(() => ({}))
    return {
      session_id: data.session_id || sessionId,
      reply: data.reply || '',
      stub: data.stub !== false,
      persisted: Boolean(data.persisted),
      detail: data.detail || '这一轮没有得到回复。',
      memories: data.memories || [],
    }
  } catch {
    return {
      session_id: sessionId,
      reply: '',
      stub: true,
      persisted: false,
      detail: '这一轮没有送到后端。',
      memories: [],
    }
  }
}

export async function loadSessions() {
  try {
    const response = await apiFetch('/api/conversation/sessions/')
    if (!response.ok) return []
    const data = await response.json()
    return data.sessions || []
  } catch {
    return []
  }
}

export async function loadSession(sessionId) {
  const response = await apiFetch(`/api/conversation/sessions/${sessionId}/`)
  if (!response.ok) return null
  return response.json()
}

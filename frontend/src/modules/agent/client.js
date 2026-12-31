const FALLBACK_STATUS = {
  product: 'AIFriends',
  ready: false,
  stub: true,
  detail: '后端状态暂时读不到。界面仍按骨架模式展示，不会假装已经接通。',
  persona: {
    name: '阿伴',
    role: '私人同伴',
    style: '平静、具体、记得你在意的事',
  },
  user: {
    display_name: '未登录',
    authenticated: false,
  },
  modules: [
    { module: 'identity', ready: false, stub: true, detail: '登录尚未接通，人设仍是本地草稿。' },
    { module: 'conversation', ready: false, stub: true, detail: '会话不会保存，消息不会发给模型。' },
    { module: 'memory', ready: false, stub: true, detail: '没有写入或检索。' },
    { module: 'tools', ready: false, stub: true, detail: '工具注册表为空。' },
    { module: 'permissions', ready: false, stub: true, detail: '有副作用的调用会被拒绝，审批界面尚未接通。' },
    { module: 'agent', ready: false, stub: true, detail: '运行时只组装上下文，不调用任何模型提供方。' },
  ],
  counts: { sessions: 0, memories: 0, tools: 0 },
}

export async function loadAgentStatus() {
  try {
    const response = await fetch('/api/agent/status/')
    if (!response.ok) {
      return FALLBACK_STATUS
    }
    return await response.json()
  } catch {
    return FALLBACK_STATUS
  }
}

export async function submitTurn(message) {
  try {
    const response = await fetch('/api/agent/turn/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ session_id: 'draft', message }),
    })
    const data = await response.json().catch(() => ({}))
    return {
      stub: true,
      reply: '',
      detail: data.detail || '对话运行时尚未接通，这条消息没有发给模型。',
    }
  } catch {
    return {
      stub: true,
      reply: '',
      detail: '对话运行时尚未接通，这条消息没有发给模型。',
    }
  }
}

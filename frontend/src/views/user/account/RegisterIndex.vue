<template>
  <section class="mx-auto flex max-w-md flex-col px-4 py-12">
    <p class="text-sm text-base-content/50">先留一个只属于你的位置</p>
    <h2 class="companion-serif mt-2 text-3xl">给自己登记</h2>
    <p class="mt-3 leading-7 text-base-content/70">注册接口还没有接通。这一页只保留原来的表单路径。</p>

    <fieldset class="fieldset mt-8 rounded-box border border-base-300 bg-base-100 p-5">
      <label class="label" for="register-username">用户名</label>
      <input id="register-username" type="text" class="input w-full" placeholder="用户名" />

      <label class="label" for="register-password">密码</label>
      <input id="register-password" type="password" class="input w-full" placeholder="密码" />

      <label class="label" for="register-password-confirm">确认密码</label>
      <input id="register-password-confirm" type="password" class="input w-full" placeholder="确认密码" />

      <button class="btn btn-primary mt-4" type="button">注册</button>
      <div class="mt-2 flex justify-end">
        <RouterLink :to="{ name: 'user-account-login-index' }" class="btn btn-sm btn-ghost">
          已经有位置？去登录
        </RouterLink>
      </div>
    </fieldset>
  </section>
</template>

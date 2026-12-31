<template>
  <section class="mx-auto flex max-w-md flex-col px-4 py-12">
    <p class="text-sm text-base-content/50">身份模块仍是骨架</p>
    <h2 class="companion-serif mt-2 text-3xl">回来坐一会儿</h2>
    <p class="mt-3 leading-7 text-base-content/70">登录接通后，记忆才会绑到你身上。现在按钮还不会提交。</p>

    <fieldset class="fieldset mt-8 rounded-box border border-base-300 bg-base-100 p-5">
      <label class="label" for="login-username">用户名</label>
      <input id="login-username" type="text" class="input w-full" placeholder="用户名" />

      <label class="label" for="login-password">密码</label>
      <input id="login-password" type="password" class="input w-full" placeholder="密码" />

      <button class="btn btn-primary mt-4" type="button">登录</button>
      <div class="mt-2 flex justify-end">
        <RouterLink :to="{ name: 'user-account-register-index' }" class="btn btn-sm btn-ghost">
          还没有位置？去注册
        </RouterLink>
      </div>
    </fieldset>
  </section>
</template>

<!-- 登录与注册共用的双栏布局，依赖插槽和图标，由两个账号页面调用。 -->
<script setup>
import { Check, CircleDashed, Clock3 } from 'lucide-vue-next'
</script>
<template>
  <main class="auth">
    <section class="poster">
      <div class="brand"><img src="/mark.svg" alt="">TaskFlow</div>
      <div class="art" aria-hidden="true">
        <div class="orbit"></div><div class="orbit inner"></div>
        <div class="sheet">
          <small>TEAM WORKSPACE</small>
          <h3>本周开发计划</h3>
          <p><Check/> 设计数据库表关系</p>
          <p><Clock3/> 开发门店查询接口</p>
          <p><CircleDashed/> 评审地图标注交互</p>
        </div>
        <span class="seal"><Check :size="38" stroke-width="3"/></span>
      </div>
      <div><h1>让每一步协作都有迹可循。</h1><p>从第一条任务，到团队共同完成的项目。</p></div>
    </section>
    <section class="entry"><slot /></section>
  </main>
</template>

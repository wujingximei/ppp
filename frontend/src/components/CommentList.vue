<!-- 任务详情的评论区，依赖评论接口及当前用户信息。 -->
<script setup>
import { ref, onMounted } from 'vue'
import { listComments, postComment, removeComment } from '../api/comments'
import { useUser } from '../stores/user'

const props = defineProps({ task: Number })
const store = useUser()
const text = ref('')
const rows = ref([])

/** 按发布时间读取对话。 */
async function load() {
  rows.value = await listComments(props.task)
}

/** 成功后清空草稿。 */
async function send() {
  await postComment(props.task, text.value)
  text.value = ''
  await load()
}

/** 删除自己的评论并重新查询。 */
async function remove(id) {
  await removeComment(id)
  await load()
}

onMounted(load)
</script>

<template>
  <section class="panel">
    <h2>评论 · {{ rows.length }}</h2>
    <article v-for="{ comment, nickname } in rows" :key="comment.id" class="line">
      <div class="row"><b>{{ nickname }}</b>
        <span>{{ comment.created_at.replace('T',' ') }}
          <button v-if="comment.user_id===store.user.id" class="plain danger" @click="remove(comment.id)">删除评论</button>
        </span>
      </div>
      <p class="prose">{{ comment.content }}</p>
    </article>
    <form class="stack" @submit.prevent="send">
      <textarea v-model.trim="text" placeholder="补充进展或提出问题…" maxlength="1000" required></textarea>
      <button class="primary" :disabled="!text">发表评论</button>
    </form>
  </section>
</template>

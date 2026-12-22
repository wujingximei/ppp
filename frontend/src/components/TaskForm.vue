<!-- 列表和详情共享的任务弹窗，依赖成员列表和字典，只向父页提交可编辑字段。 -->
<script setup>
import { reactive } from 'vue'
import { ElDialog } from 'element-plus'
import { priorities, states } from '../labels'

const props = defineProps({ task: Object, members: Array })
const emit = defineEmits(['save', 'close'])
const form = reactive({
  title: props.task?.title || '',
  description: props.task?.description || '',
  status: props.task?.status || 'todo',
  priority: props.task?.priority || 'medium',
  assignee_id: props.task?.assignee_id ?? null,
  due_date: props.task?.due_date || '',
})

/** 将日期控件的空字符串转换为数据库允许的 null。 */
function submit() {
  emit('save', { ...form, due_date: form.due_date || null })
}
</script>
<template>
  <ElDialog :model-value="true" :title="task ? '编辑任务' : '创建任务'" width="540px" @close="emit('close')">
    <form class="stack" @submit.prevent="submit">
      <label>任务标题<input v-model.trim="form.title" maxlength="120" required placeholder="需要完成什么？"></label>
      <label>描述<textarea v-model="form.description" maxlength="2000"></textarea></label>
      <div class="pair">
        <label>任务负责人<select v-model="form.assignee_id">
          <option :value="null">未分配</option>
          <option v-for="m in members" :key="m.id" :value="m.id">{{ m.nickname }} (@{{ m.username }})</option>
        </select></label>
        <label>截止日期<input type="date" v-model="form.due_date"></label>
        <label>状态<select v-model="form.status">
          <option v-for="(name,key) in states" :key="key" :value="key">{{ name }}</option>
        </select></label>
        <label>优先级<select v-model="form.priority">
          <option v-for="(name,key) in priorities" :key="key" :value="key">{{ name }}</option>
        </select></label>
      </div>
      <button class="primary">{{ task ? '保存修改' : '提交任务' }}</button>
    </form>
  </ElDialog>
</template>

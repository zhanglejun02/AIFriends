<script setup>
import avatar from '@/assets/yiyi-avatar.png'

defineProps({
  size: {
    type: String,
    default: 'md',
  },
})

const sizes = {
  sm: 'size-8',
  md: 'size-11',
  lg: 'size-16',
}
</script>

<template>
  <img
    :src="avatar"
    alt="怡怡"
    class="rounded-full object-cover ring-2 ring-primary/20"
    :class="sizes[size] || sizes.md"
  />
</template>

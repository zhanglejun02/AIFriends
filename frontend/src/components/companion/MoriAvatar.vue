<script setup>
import symbol from '@/assets/mori/logo/mori-symbol.svg'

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
    :src="symbol"
    alt="mori"
    class="rounded-full bg-[#eff6df] object-contain"
    :class="sizes[size] || sizes.md"
  />
</template>

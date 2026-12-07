<script setup>
import { nextTick, reactive, ref } from 'vue'

import { responseJson } from './api.js'

const conversation = reactive({ messages: [], threadId: null, pending: false, error: '' })
const chatOpen = ref(false)
const chatLauncher = ref(null)
const chatInput = ref(null)
const transcript = ref(null)
const question = ref('')

async function openChat() {
  chatOpen.value = true
  await scrollChat()
  chatInput.value?.focus()
}

async function closeChat() {
  chatOpen.value = false
  await nextTick()
  chatLauncher.value?.focus()
}

function toggleChat() {
  return chatOpen.value ? closeChat() : openChat()
}

async function scrollChat() {
  await nextTick()
  if (transcript.value) {
    transcript.value.scrollTop = transcript.value.scrollHeight
  }
}

async function sendQuestion(text = question.value) {
  const chat = conversation
  const message = text.trim()
  if (chat.pending || !message) return

  question.value = ''
  chat.error = ''
  chat.pending = true
  chat.messages.push({ role: 'user', text: message })
  void nextTick(() => chatInput.value?.focus())
  void scrollChat()

  try {
    const result = await responseJson(await fetch('/api/agent/query', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message,
        thread_id: chat.threadId,
      }),
    }))

    chat.threadId = result.thread_id
    chat.messages.push({ role: 'assistant', text: result.reply })
  } catch {
    chat.error = 'HappySmartHome could not finish that request. Try sending your question again.'
    if (!question.value) {
      question.value = message
    }
  } finally {
    chat.pending = false
    void scrollChat()
  }
}
</script>

<template>
  <div class="chat-widget">
    <section
      id="support-chat"
      v-show="chatOpen"
      class="chat-panel"
      role="dialog"
      aria-labelledby="chat-title"
      @keydown.esc.stop="closeChat"
    >
      <header class="chat-header">
        <h2 id="chat-title">HappySmartHome Agent</h2>
        <button class="close-button" type="button" aria-label="Close chat" @click="closeChat">&times;</button>
      </header>

      <div ref="transcript" class="transcript" role="log" aria-label="Conversation">
        <p v-if="!conversation.messages.length" class="chat-intro">
          Ask about product availability, suppliers, reviews, or anything else on your mind. Include a product name or ID for more personalized answers.
        </p>
        <div v-for="(message, index) in conversation.messages" :key="index" :class="['message', message.role]">
          <span class="sr-only">{{ message.role === 'user' ? 'You: ' : 'HappySmartHome: ' }}</span>{{ message.text }}
        </div>
        <p v-if="conversation.pending" class="chat-status" role="status"><span aria-hidden="true"></span>Looking up your answer (it might take up to 30 seconds)&hellip;</p>
      </div>

      <form class="chat-form" @submit.prevent="sendQuestion()">
        <p v-if="conversation.error" class="chat-error" role="alert">{{ conversation.error }}</p>
        <div class="chat-input-row">
          <label class="sr-only" for="question">Your question</label>
          <input id="question" ref="chatInput" v-model="question" autocomplete="off" placeholder="Ask a question" />
          <button type="submit" :disabled="!question.trim() || conversation.pending">Send</button>
        </div>
      </form>
    </section>

    <button
      ref="chatLauncher"
      class="chat-launcher"
      type="button"
      aria-controls="support-chat"
      :aria-expanded="chatOpen"
      @click="toggleChat"
    >
      <span class="chat-icon" aria-hidden="true"></span>
      Chat
    </button>
  </div>
</template>

import { onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'

export interface KeyboardShortcut {
  key: string
  ctrl?: boolean
  shift?: boolean
  alt?: boolean
  meta?: boolean
  action: () => void
  description: string
}

export function useKeyboardShortcuts(shortcuts: KeyboardShortcut[]) {
  const router = useRouter()

  function handleKeyPress(event: KeyboardEvent) {
    // Don't trigger shortcuts when typing in input fields
    const target = event.target as HTMLElement
    if (
      target.tagName === 'INPUT' ||
      target.tagName === 'TEXTAREA' ||
      target.isContentEditable
    ) {
      return
    }

    shortcuts.forEach((shortcut) => {
      const keyMatches = event.key.toLowerCase() === shortcut.key.toLowerCase()
      const ctrlMatches = !shortcut.ctrl || event.ctrlKey || event.metaKey
      const shiftMatches = !shortcut.shift || event.shiftKey
      const altMatches = !shortcut.alt || event.altKey
      const metaMatches = !shortcut.meta || event.metaKey

      if (
        keyMatches &&
        ctrlMatches &&
        shiftMatches &&
        altMatches &&
        metaMatches &&
        (shortcut.ctrl === event.ctrlKey || shortcut.ctrl === event.metaKey) &&
        (shortcut.shift === event.shiftKey) &&
        (shortcut.alt === event.altKey)
      ) {
        event.preventDefault()
        shortcut.action()
      }
    })
  }

  onMounted(() => {
    window.addEventListener('keydown', handleKeyPress)
  })

  onUnmounted(() => {
    window.removeEventListener('keydown', handleKeyPress)
  })

  return {
    shortcuts,
  }
}

// Global shortcuts that work everywhere
export function useGlobalShortcuts() {
  const router = useRouter()

  const shortcuts: KeyboardShortcut[] = [
    {
      key: 'h',
      ctrl: false,
      description: 'Go to Dashboard',
      action: () => router.push('/'),
    },
    {
      key: 'd',
      ctrl: false,
      description: 'Go to Datasets',
      action: () => router.push('/datasets'),
    },
    {
      key: 't',
      ctrl: false,
      description: 'Go to Training',
      action: () => router.push('/training'),
    },
    {
      key: 'e',
      ctrl: false,
      description: 'Go to Experiments',
      action: () => router.push('/experiments'),
    },
    {
      key: 'm',
      ctrl: false,
      description: 'Go to Models',
      action: () => router.push('/models'),
    },
    {
      key: 'c',
      ctrl: false,
      description: 'Go to Chat',
      action: () => router.push('/chat'),
    },
    {
      key: ',',
      ctrl: false,
      description: 'Go to Settings',
      action: () => router.push('/settings'),
    },
    {
      key: '?',
      ctrl: false,
      description: 'Show keyboard shortcuts',
      action: () => {
        // Will be implemented to show shortcuts modal
        console.log('Show shortcuts modal')
      },
    },
  ]

  useKeyboardShortcuts(shortcuts)

  return { shortcuts }
}

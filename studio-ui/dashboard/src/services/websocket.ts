import { ref } from 'vue'

export type WebSocketEventType =
  | 'training_progress'
  | 'training_complete'
  | 'training_failed'
  | 'experiment_update'
  | 'model_ready'
  | 'chat_message'
  | 'task_progress'     // FastWorker message type
  | 'task_complete'     // FastWorker message type
  | 'task_failed'       // FastWorker message type

export interface WebSocketMessage {
  type: WebSocketEventType
  data?: any
  timestamp?: string
  // FastWorker fields
  task_id?: string
  experiment_id?: number
  progress?: number
  message?: string
  status?: string
  result?: any
  error?: any
}

type EventCallback = (data: any) => void

class WebSocketService {
  private ws: WebSocket | null = null
  private reconnectAttempts = 0
  private maxReconnectAttempts = 5
  private reconnectDelay = 3000
  private listeners = new Map<WebSocketEventType, Set<EventCallback>>()
  private reconnectTimer: number | null = null

  public connected = ref(false)
  public connecting = ref(false)

  connect(url: string = 'ws://localhost:8001') {
    if (this.ws?.readyState === WebSocket.OPEN) {
      console.log('WebSocket already connected')
      return
    }

    this.connecting.value = true
    console.log('Connecting to WebSocket:', url)

    try {
      this.ws = new WebSocket(url)

      this.ws.onopen = () => {
        console.log('WebSocket connected')
        this.connected.value = true
        this.connecting.value = false
        this.reconnectAttempts = 0
      }

      this.ws.onmessage = (event) => {
        try {
          const message: WebSocketMessage = JSON.parse(event.data)
          this.handleMessage(message)
        } catch (error) {
          console.error('Failed to parse WebSocket message:', error)
        }
      }

      this.ws.onerror = (error) => {
        console.error('WebSocket error:', error)
        this.connecting.value = false
      }

      this.ws.onclose = () => {
        console.log('WebSocket disconnected')
        this.connected.value = false
        this.connecting.value = false
        this.attemptReconnect(url)
      }
    } catch (error) {
      console.error('Failed to create WebSocket:', error)
      this.connecting.value = false
      this.attemptReconnect(url)
    }
  }

  private attemptReconnect(url: string) {
    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      console.log('Max reconnect attempts reached')
      return
    }

    this.reconnectAttempts++
    const delay = this.reconnectDelay * this.reconnectAttempts

    console.log(`Reconnecting in ${delay}ms (attempt ${this.reconnectAttempts}/${this.maxReconnectAttempts})`)

    this.reconnectTimer = window.setTimeout(() => {
      this.connect(url)
    }, delay)
  }

  disconnect() {
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer)
      this.reconnectTimer = null
    }

    if (this.ws) {
      this.ws.close()
      this.ws = null
    }

    this.connected.value = false
    this.connecting.value = false
    this.reconnectAttempts = 0
  }

  send(type: WebSocketEventType, data: any) {
    if (this.ws?.readyState === WebSocket.OPEN) {
      const message: WebSocketMessage = {
        type,
        data,
        timestamp: new Date().toISOString(),
      }
      this.ws.send(JSON.stringify(message))
    } else {
      console.warn('WebSocket not connected, cannot send message')
    }
  }

  on(type: WebSocketEventType, callback: EventCallback) {
    if (!this.listeners.has(type)) {
      this.listeners.set(type, new Set())
    }
    this.listeners.get(type)!.add(callback)

    // Return unsubscribe function
    return () => {
      this.off(type, callback)
    }
  }

  off(type: WebSocketEventType, callback: EventCallback) {
    const callbacks = this.listeners.get(type)
    if (callbacks) {
      callbacks.delete(callback)
    }
  }

  private handleMessage(message: WebSocketMessage) {
    // Map FastWorker events to our application events
    let eventType = message.type
    let eventData = message.data || message

    // Map task_progress → training_progress
    if (message.type === 'task_progress') {
      eventType = 'training_progress'
      eventData = {
        experimentId: message.experiment_id,
        progress: message.progress,
        message: message.message,
        status: message.status,
      }
    }

    // Map task_complete → training_complete
    if (message.type === 'task_complete') {
      eventType = 'training_complete'
      eventData = {
        experimentId: message.experiment_id,
        result: message.result,
        status: message.status,
      }
    }

    // Map task_failed → training_failed
    if (message.type === 'task_failed') {
      eventType = 'training_failed'
      eventData = {
        experimentId: message.experiment_id,
        error: message.error,
        status: message.status,
      }
    }

    // Trigger callbacks for this event type
    const callbacks = this.listeners.get(eventType)
    if (callbacks) {
      callbacks.forEach((callback) => {
        try {
          callback(eventData)
        } catch (error) {
          console.error(`Error in WebSocket callback for ${eventType}:`, error)
        }
      })
    }
  }

  getConnectionStatus() {
    return {
      connected: this.connected.value,
      connecting: this.connecting.value,
      readyState: this.ws?.readyState,
    }
  }
}

// Singleton instance
export const websocketService = new WebSocketService()

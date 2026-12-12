import {useEffect} from 'react'
import {useLocation} from 'react-router-dom'

const key = 'cookai.audience.v1'
let browser: string | undefined

function browserId() {
  if (browser) return browser
  const stored = localStorage.getItem(key)
  browser = stored || crypto.randomUUID()
  if (!stored) localStorage.setItem(key, browser)
  return browser
}

export function activity(action: 'view' | 'heartbeat' | 'search' | 'ai') {
  if (location.origin !== 'https://cook-ai-theta.vercel.app' ||
      document.visibilityState !== 'visible' || navigator.doNotTrack === '1') return
  const variant = location.pathname.match(/^\/(a|b)(?:\/|$)/)?.[1].toUpperCase() ?? '-'
  try {
    void fetch('/api/activity', {
      method: 'POST', credentials: 'omit', referrerPolicy: 'origin',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({browser: browserId(), variant, action}),
    }).catch(() => {})
  } catch {
    // Disabled storage must not interfere with cooking or authentication.
  }
}

export function Audience() {
  const {pathname} = useLocation()
  useEffect(() => {
    if (pathname === '/') return
    let viewed = false
    const report = () => {
      if (document.visibilityState !== 'visible') return
      activity(viewed ? 'heartbeat' : 'view')
      viewed = true
    }
    report()
    const timer = window.setInterval(report, 30000)
    document.addEventListener('visibilitychange', report)
    return () => {
      window.clearInterval(timer)
      document.removeEventListener('visibilitychange', report)
    }
  }, [pathname])
  return null
}

import { useCallback, useState } from 'react'

export type SpeechLang = 'id-ID' | 'en-US'

export function useSpeech() {
  const [enabled, setEnabled] = useState<boolean>(true)
  const [lang, setLang] = useState<SpeechLang>('id-ID')
  const [rate, setRate] = useState<number>(1.0)

  const speak = useCallback(
    (text: string, force = false) => {
      if (!text.trim()) return
      if (!force && !enabled) return
      if (typeof window === 'undefined' || !('speechSynthesis' in window)) return
      window.speechSynthesis.cancel()
      const utter = new SpeechSynthesisUtterance(text)
      utter.lang = lang
      utter.rate = rate
      window.speechSynthesis.speak(utter)
    },
    [enabled, lang, rate],
  )

  const speakLetter = useCallback(
    (letter: string, force = false) => {
      const phrase = lang === 'id-ID' ? 'Huruf ' + letter : 'Letter ' + letter
      speak(phrase, force)
    },
    [lang, speak],
  )

  return { enabled, setEnabled, lang, setLang, rate, setRate, speak, speakLetter }
}

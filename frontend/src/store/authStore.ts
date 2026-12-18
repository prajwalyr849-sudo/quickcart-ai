import { create } from "zustand"
import { persist } from "zustand/middleware"

export interface DemoUser {
  name: string
  email: string
}

interface AuthStore {
  user: DemoUser | null
  signIn: (user: DemoUser) => void
  signOut: () => void
}

export const useAuthStore = create<AuthStore>()(
  persist(
    (set) => ({
      user: null,
      signIn: (user) => set({ user }),
      signOut: () => set({ user: null }),
    }),
    { name: "quickcart-demo-auth" },
  ),
)

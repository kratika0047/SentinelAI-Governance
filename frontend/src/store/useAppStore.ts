import { create } from 'zustand';

interface AppState {
  apiToken: string | null;
  setApiToken: (token: string | null) => void;
}

const useAppStore = create<AppState>((set) => ({
  apiToken: null,
  setApiToken: (token) => set({ apiToken: token }),
}));

export default useAppStore;

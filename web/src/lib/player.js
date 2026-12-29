import { createContext, useContext } from 'react'

/** Shared by every signed-in page: the result from the model, the selected song, and display settings. */
export const PlayerContext = createContext(null)
export const usePlayer = () => useContext(PlayerContext)

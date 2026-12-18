import { create } from "zustand"
import { persist } from "zustand/middleware"

export interface DeliveryAddress {
  id: string
  recipientName: string
  mobile: string
  house: string
  building: string
  street: string
  landmark: string
  city: string
  state: string
  pinCode: string
  addressType: "Home" | "Work" | "Other"
}

interface AddressStore {
  addresses: DeliveryAddress[]
  selectedId: string | null
  addAddress: (address: DeliveryAddress) => void
  updateAddress: (address: DeliveryAddress) => void
  removeAddress: (id: string) => void
  selectAddress: (id: string) => void
}

export const useAddressStore = create<AddressStore>()(
  persist(
    (set) => ({
      addresses: [],
      selectedId: null,
      addAddress: (address) =>
        set((state) => ({
          addresses: [...state.addresses, address],
          selectedId: state.selectedId || address.id,
        })),
      updateAddress: (address) =>
        set((state) => ({
          addresses: state.addresses.map((item) => (item.id === address.id ? address : item)),
        })),
      removeAddress: (id) =>
        set((state) => ({
          addresses: state.addresses.filter((item) => item.id !== id),
          selectedId: state.selectedId === id ? null : state.selectedId,
        })),
      selectAddress: (id) => set({ selectedId: id }),
    }),
    { name: "quickcart-demo-addresses" },
  ),
)

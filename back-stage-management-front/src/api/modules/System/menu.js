import ajax from "@/api/ajax"
import base from "@/api/base"

export const getMenus = () => {
  return ajax.get(base.get_menu);
}

export const toAddMenu = (data) => {
  return ajax.post(base.add_menu, data)
}

export const toUpdateMenu = (id,data) => {
  return ajax.post(`${base.update_menu}${id}/`, data)
}

export const toDeleteMenu = (id) => {
  return ajax.post(`${base.delete_menu}${id}/`)
}

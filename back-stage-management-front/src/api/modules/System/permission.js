import ajax from "@/api/ajax"
import base from "@/api/base"

export const getPermissions = () => {
  return ajax.get(base.get_permissions);
}

export const toDeletePermission = (id) => {
  return ajax.post(`${base.delete_permission}${id}/`)
}

export const toAddPermission = (data) => {
  return ajax.post(`${base.add_permission}`, data)
}

export const toUpdatePermission = (id, data) => {
  return ajax.post(`${base.update_permission}${id}/`, data)
}

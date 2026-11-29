import ajax from "@/api/ajax"
import base from "@/api/base"
import qs from 'qs'; 

export const getForms = (params) => {
  return ajax.get(base.get_forms,{params:params});
}

export const toDeleteForm = (id) => {
  return ajax.post(`${base.delete_form}${id}/delete/`)
}

export const toGetFormDetail = (id) => {
  return ajax.get(`${base.get_form_detail}${id}/`)
}

export const toAddForm = (data) => {
  return ajax.post(base.add_form,data)
}

export const toUpdateForm = (id, data) => {
  return ajax.post(`${base.update_form}${id}/`, data)
}

export const CheckFormCode = (params) => {
  return ajax.get(base.check_form_code, {params:params})
}



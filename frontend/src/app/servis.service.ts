import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';

@Injectable({
  providedIn: 'root'
})
export class ServisService {

  constructor(public http: HttpClient) { }
}


// ליצור משתנה עם כתובת השרת

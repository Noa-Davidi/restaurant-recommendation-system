import { Injectable } from '@angular/core';

@Injectable({
  providedIn: 'root'
})
export class UserService {
  setUserMail(mail: string) {
    localStorage.setItem('userMail', mail);
  }

  getUserMail(): string {
    return localStorage.getItem('userMail') || '';
  }

  setUserId(id: string) {
    localStorage.setItem('userId', id);
  }

  getUserId(): string {
    return localStorage.getItem('userId') || '';
  }
}
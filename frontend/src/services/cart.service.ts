// import { Injectable } from '@angular/core';
// export interface CartItem {
//   name: string; // שם ייחודי באנגלית
//   price: number;
//   imgSrc?: string;
//   quantity: number;
// }

// @Injectable({
//   providedIn: 'root'
// })
// export class CartService {
//   private cart: CartItem[] = [];

//   constructor() {
//     const saved = localStorage.getItem('cart');
//     this.cart = saved ? JSON.parse(saved) : [];
//   }

//   getCart(): CartItem[] {
//     return this.cart;
//   }
//   addItem(item: CartItem) {
//     // חפש לפי name שהוא מזהה ייחודי
//     const found = this.cart.find(i => i.name === item.name);
//     if (found) {
//       found.quantity += item.quantity;
//     } else {
//       this.cart.push({ ...item });
//     }
//     this.save();
//   }

//   removeItem(name: string) {
//     this.cart = this.cart.filter(i => i.name !== name);
//     this.save();
//   }

//   clearCart() {
//     this.cart = [];
//     this.save();
//   }

//   save() {
//     localStorage.setItem('cart', JSON.stringify(this.cart));
//   }


// }


import { Injectable } from '@angular/core';
export interface CartItem {
  name: string; // שם ייחודי באנגלית
  price: number;
  // imgSrc?: string;
  quantity: number;
}

@Injectable({
  providedIn: 'root'
})
export class CartService {
  private cart: CartItem[] = [];

  constructor() {
    const saved = localStorage.getItem('cart');
    this.cart = saved ? JSON.parse(saved) : [];
  }

  getCart(): CartItem[] {
    return this.cart;
  }
  addItem(item: CartItem) {
    const found = this.cart.find(i => i.name === item.name);
    if (found) {
      found.quantity += item.quantity;
    } else {
      this.cart.push({ ...item });
    }
    this.save();
  }

  removeItem(name: string) {
    this.cart = this.cart.filter(i => i.name !== name);
    this.save();
  }

  clearCart() {
    this.cart = [];
    this.save();
  }

  save() {
    localStorage.setItem('cart', JSON.stringify(this.cart));
  }
}

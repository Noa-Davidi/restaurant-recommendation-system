
import { Injectable } from '@angular/core';

export interface CartItem {
  name: string;
  price: number;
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

  updateQuantity(name: string, quantity: number) {
    const item = this.cart.find(i => i.name === name);

    if (item && quantity > 0) {
      item.quantity = quantity;
      this.save();
    }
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

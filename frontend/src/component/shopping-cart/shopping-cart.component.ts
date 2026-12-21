
import { Component, AfterViewInit } from '@angular/core';
import { Router } from '@angular/router';
import { CartService, CartItem } from '../../services/cart.service';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-shopping-cart',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './shopping-cart.component.html',
  styleUrl: './shopping-cart.component.css'
})
export class ShoppingCartComponent implements AfterViewInit {
  cart: CartItem[] = [];
  total: number = 0;

  constructor(
    private router: Router,
    private cartService: CartService
  ) {
    this.cart = this.cartService.getCart();
    this.calculateTotal();
  }

  ngAfterViewInit() {
    window.addEventListener("scroll", () => {
      const winScroll =
        document.body.scrollTop || document.documentElement.scrollTop;

      const height =
        document.documentElement.scrollHeight -
        document.documentElement.clientHeight;

      const scrolled = height > 0 ? (winScroll / height) * 100 : 0;

      const bar = document.getElementById("progress-bar");
      if (bar) bar.style.width = scrolled + "%";
    });
  }

  increase(item: CartItem) {
    this.cartService.updateQuantity(item.name, item.quantity + 1);
    this.calculateTotal();
  }

  decrease(item: CartItem) {
    if (item.quantity > 1) {
      this.cartService.updateQuantity(item.name, item.quantity - 1);
      this.calculateTotal();
    }
  }

  remove(item: CartItem) {
    this.cartService.removeItem(item.name);
    this.cart = this.cartService.getCart();
    this.calculateTotal();
  }

  calculateTotal() {
    this.total = this.cart.reduce(
      (sum, item) => sum + item.price * item.quantity,
      0
    );
  }

  goToPay() {
    const dishes = this.cart.flatMap(item =>
      Array(item.quantity).fill(item.name)
    );

    localStorage.setItem('orderDishes', JSON.stringify(dishes));
    this.router.navigate(['/pay']);
  }

  goToMenu() {
    this.router.navigate(['/menu']);
  }

  returnToRecomendation() {
    this.router.navigate(['/recommendations']);
  }
}

// import { Component } from '@angular/core';

// @Component({
//   selector: 'app-shopping-cart',
//   imports: [],
//   templateUrl: './shopping-cart.component.html',
//   styleUrl: './shopping-cart.component.css'
// })
// export class ShoppingCartComponent {

// }


import { Component } from '@angular/core';
import { Router } from '@angular/router';
import { AfterViewInit } from '@angular/core';
import { CartService } from '../../services/cart.service';
import { CommonModule } from '@angular/common';



interface CartItem {
  name: string;
  price: number;
  quantity: number;
}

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

  constructor(private router: Router, private cartService: CartService) {
    // טען את הסל מ-localStorage (או ממקור אחר)
    const storedCart = localStorage.getItem('cart');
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
      const scrolled = (winScroll / height) * 100;
      const bar = document.getElementById("progress-bar");
      if (bar) bar.style.width = scrolled + "%";
    });
  }

  increase(item: CartItem) {
    item.quantity++;
    this.saveCart();
  }

  decrease(item: CartItem) {
    if (item.quantity > 1) {
      item.quantity--;
      this.saveCart();
    }
  }

  remove(item: CartItem) {
  this.cartService.removeItem(item.name);
  this.cart = this.cartService.getCart();
  this.calculateTotal();
  }

  calculateTotal() {
    this.total = this.cart.reduce((sum, item) => sum + item.price * item.quantity, 0);
  }

  saveCart() {
    localStorage.setItem('cart', JSON.stringify(this.cart));
    this.calculateTotal();
  }

  goToPay() {
    // שמור את שמות המנות בלבד ל-localStorage עבור עמוד התשלום
    const dishes = this.cart.flatMap(item => Array(item.quantity).fill(item.name));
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



import { Component, OnInit } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { CommonModule } from '@angular/common';
import { CartService } from '../../services/cart.service';
import { environment } from '../../environments/environment';

interface MenuItem {
  Name_of_the_dish: string;
  category: string;
  Dish_details: string;
  Cost: number;
}

interface CartItem extends MenuItem {
  quantity: number;
}

@Component({
  selector: 'app-menu',
  templateUrl: './menu.component.html',
  styleUrl: './menu.component.css',
  standalone: true,
  imports: [FormsModule, CommonModule]
})
export class MenuComponent implements OnInit {
  menu: MenuItem[] = [];
  filteredMenu: MenuItem[] = [];
  categories: string[] = [
    'ארוחות בוקר',
    'מנות פתיחה',
    'איטלקי',
    'מנות עיקריות',
    'כריכים',
    'סלטים',
    'מסיבת פנקייקים',
    'קינוחים'
  ];
  search = '';
  selectedCategory = '';
  maxPrice: number | null = null;

  cart: CartItem[] = [];
  showCart = false;

  constructor(
    private http: HttpClient,
    private router: Router,
    private cartService: CartService
  ) {}

  ngOnInit() {
    this.http.get<MenuItem[]>(`${environment.apiUrl}/data/menu`).subscribe(data => {
      console.log('Menu data:', data);
      this.menu = data;
      this.filteredMenu = data;
    });
  }

  filterMenu() {
    this.filteredMenu = this.menu.filter(item => {
      const matchesCategory = this.selectedCategory ? item.category === this.selectedCategory : true;
      const matchesPrice = this.maxPrice !== null && this.maxPrice !== undefined && this.maxPrice !== 0 ? item.Cost <= this.maxPrice : true;
      const matchesSearch = this.search ? (
        item.Name_of_the_dish.includes(this.search) ||
        item.Dish_details.includes(this.search)
      ) : true;
      return matchesCategory && matchesPrice && matchesSearch;
    });
  }

  addToCart(item: MenuItem) {
    // עדכון הסל המקומי (לשימוש מיידי בתצוגה)
    const found = this.cart.find(ci => ci.Name_of_the_dish === item.Name_of_the_dish);
    if (found) {
      found.quantity++;
    } else {
      this.cart.push({ ...item, quantity: 1 });
    }
    this.showCart = true;

    // עדכון הסל הגלובלי (CartService)
    this.cartService.addItem({
      name: item.Name_of_the_dish,
      price: item.Cost,
      quantity: 1
    });
  }

  removeFromCart(item: CartItem) {
    this.cart = this.cart.filter(ci => ci.Name_of_the_dish !== item.Name_of_the_dish);
  }

  increaseQty(item: CartItem) {
    item.quantity++;
  }

  decreaseQty(item: CartItem) {
    if (item.quantity > 1) {
      item.quantity--;
    } else {
      this.removeFromCart(item);
    }
  }

  get totalPrice(): number {
    return this.cart.reduce((sum, item) => sum + item.Cost * item.quantity, 0);
  }

  goToCart() {
    this.router.navigate(['/shopping-cart']);
  }

  returnToRecomendation() {
    this.router.navigate(['/recommendations']);
  }


  menuView() {
    this.http.get(`${environment.apiUrl}/data/menu`);
  }

  getMenuByCategory() {
    const grouped: { [key: string]: any[] } = {};
    for (const item of this.filteredMenu) {
      const cat = item.category || 'ללא קטגוריה';
      if (!grouped[cat]) {
        grouped[cat] = [];
      }
      grouped[cat].push(item);
    }
    return grouped;
  }

}

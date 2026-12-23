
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
  showToast = false;
  toastMessage = '';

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

  get cartCount(): number {
    return this.cartService.getCart().length;
  }

  filterMenu() {
    this.filteredMenu = this.menu.filter(item => {
      const matchesCategory = this.selectedCategory
        ? item.category === this.selectedCategory
        : true;

      const matchesPrice =
        this.maxPrice !== null && this.maxPrice !== 0
          ? item.Cost <= this.maxPrice
          : true;

      const matchesSearch = this.search
        ? item.Name_of_the_dish.includes(this.search) ||
          item.Dish_details.includes(this.search)
        : true;

      return matchesCategory && matchesPrice && matchesSearch;
    });
  }

  addToCart(item: MenuItem) {
    this.cartService.addItem({
      name: item.Name_of_the_dish,
      price: item.Cost,
      quantity: 1
    });

    this.toastMessage = `${item.Name_of_the_dish} נוספה לסל!`;
    this.showToast = true;

    setTimeout(() => {
      this.showToast = false;
    }, 2000);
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

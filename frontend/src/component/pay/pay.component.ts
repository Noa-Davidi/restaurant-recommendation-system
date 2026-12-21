import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import { UserService } from '../../services/user.service';
import { provideHttpClient } from '@angular/common/http';
import { environment } from '../../environments/environment';
import { CartService } from '../../services/cart.service';

@Component({
  selector: 'app-pay',
  standalone: true,
  imports: [FormsModule, CommonModule],
  templateUrl: './pay.component.html',
  styleUrl: './pay.component.css'
})



export class PayComponent {
  cardHolder = '';
  cardNumber = '';
  expiry = '';
  cvv = '';
  orderSuccess = false;
  orderError = false;

  cardHolderPreview = '';
  cardNumberPreview = '';
  expiryPreview = '';

  // נטען את המנות מהעגלה (localStorage) - כל מופע של מנה בנפרד
  orderDishes: string[] = JSON.parse(localStorage.getItem('orderDishes') || '[]');
  orderDate: string = new Date().toISOString().slice(0, 10);
  orderHour: string = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

  constructor(
  private http: HttpClient,
  private userService: UserService,
  private cartService: CartService
 ) {}

  updateCardHolderPreview() {
    this.cardHolderPreview = this.cardHolder || 'YOUR NAME';
  }

  onCardNumberInput(event: any) {
    let value = event.target.value.replace(/\D/g, '');
    if (value.length > 16) value = value.slice(0, 16);
    let parts = value.match(/.{1,4}/g) || [];
    this.cardNumber = parts.join(' ');
    this.cardNumberPreview = this.cardNumber || '•••• •••• •••• ••••';
  }

  onExpiryInput(event: any) {
    let value = event.target.value.replace(/\D/g, '');
    if (value.length > 4) value = value.slice(0, 4);
    if (value.length > 2) {
      value = value.slice(0, 2) + '/' + value.slice(2);
    }
    this.expiry = value;
    this.expiryPreview = this.expiry || 'MM/YY';
  }

  onCvvInput(event: any) {
    let value = event.target.value.replace(/\D/g, '');
    if (value.length > 3) value = value.slice(0, 3);
    this.cvv = value;
  }

  submitOrder() {
    console.log('submitOrder called');
    const customerMail = this.userService.getUserMail();
    console.log('customerMail:', customerMail);
    console.log('orderDishes:', this.orderDishes);
  
    if (!this.cardNumber || !this.expiry || !this.cvv || !this.cardHolder || !customerMail) {
      this.orderError = true;
      this.orderSuccess = false;
      console.log('Missing fields');
      return;
    }
  
    const orderData = {
      mail: customerMail,
      orderDate: this.orderDate,
      orderHour: this.orderHour,
      dishes: this.orderDishes
    };
    console.log('Sending orderData:', orderData);
  
    this.http.post(`${environment.apiUrl}/order`, orderData).subscribe({
      next: () => {
        this.orderSuccess = true;
        this.orderError = false;
        
        // ניקוי העגלה ורשימת המנות לאחר הזמנה מוצלחת
        this.cartService.clearCart();
        localStorage.removeItem('orderDishes');
      },
      error: (err) => {
        this.orderError = true;
        this.orderSuccess = false;
        console.error('Order error:', err);
      }
    });
  }
}

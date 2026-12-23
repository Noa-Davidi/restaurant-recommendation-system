import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import { UserService } from '../../services/user.service';
import { Router } from '@angular/router';
import { CartService } from '../../services/cart.service';
import { environment } from '../../environments/environment';

@Component({
  selector: 'app-recommendation',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './recommendation.component.html',
  styleUrls: ['./recommendation.component.css']
})
export class RecommendationComponent implements OnInit {
  recommendationsByCategory: { [key: string]: any[] } = {};

  constructor(
    private http: HttpClient,
    private userService: UserService,
    private router: Router,
    private cartService: CartService
  ) { }

    recommendations: any[] = [];
    showToast = false;
    toastMessage = '';


  ngOnInit(): void {
    this.getRecommendations();
  }  
  
  getRecommendations(): void {
    const email = this.userService.getUserMail() || localStorage.getItem('userMail') || '';
    this.http.post<any>(`${environment.apiUrl}/recommend`, { mail: email })
      .subscribe(
        (response) => {
          // אם השרת מחזיר recommendations כאובייקט של קטגוריות
          if (response.recommendations && typeof response.recommendations === 'object' && !Array.isArray(response.recommendations)) {
            // מאחדים את כל ההמלצות למערך אחד
            this.recommendations = Object.values(response.recommendations).flat();
          } else {
            // אם זו כבר רשימה
            this.recommendations = response.recommendations || [];
          }
        },
        (error) => {
          this.recommendations = [];
        }
      );
  }

  getCategoryTitle(key: string): string {
    switch (key) {
      case 'new_customer': return ' 🔥לקוחות הדומים לך אהבו';
      case 'similar_last_order': return 'דומה למנה האחרונה שלך';
      case 'similar_to_popular': return '🔥דומה למנה הפופולארית שלך';
      default: return key;
    }
  }

  addToCart(product: any) {
    this.cartService.addItem({
      name: product.Name_of_the_dish,
      price: product.Cost,
      quantity: 1
    });

    this.toastMessage = `${product.Name_of_the_dish} נוספה לסל!`;
    this.showToast = true;

    setTimeout(() => {
      this.showToast = false;
    }, 2000);
  }

  goToMenu(): void {
    this.router.navigate(['/menu']);
  }

  goToRecommendations(): void {
    this.router.navigate(['/recommendation']);
  }
}

// import { Component, OnInit } from '@angular/core';
// import { CommonModule } from '@angular/common';
// import { HttpClient } from '@angular/common/http';
// import { UserService } from '../../services/user.service';
// import { Router } from '@angular/router';
// import { CartService } from '../../services/cart.service';

// @Component({
//   selector: 'app-recommendation',
//   standalone: true,
//   imports: [CommonModule],
//   templateUrl: './recommendation.component.html',
//   styleUrls: ['./recommendation.component.css']
// })
// export class RecommendationComponent implements OnInit {
//   recommendationsByCategory: { [key: string]: any[] } = {};
//   menu: any[] = []; // כל התפריט (למציאת פריט מלא לפי שם)

//   constructor(
//     private http: HttpClient,
//     private userService: UserService,
//     private router: Router,
//     private cartService: CartService
//   ) { }

//   ngOnInit(): void {
//     this.getMenu(); // טען את התפריט המלא
//     this.getRecommendations();
//   }

//   getMenu() {
//     // טען את כל התפריט מהשרת (התאם את ה-URL לפי הצורך)
//     this.http.get<any[]>('http://localhost:5000/menu').subscribe(data => {
//       this.menu = data;
//     });
//   }

//   getRecommendations(): void {
//     const email = this.userService.getUserMail() || localStorage.getItem('userMail') || '';
//     this.http.post<any>('http://localhost:5000/recommend', { mail: email })
//       .subscribe(
//         (response) => {
//           const recs = response.recommendations || {};
//           Object.keys(recs).forEach(key => {
//             if (!Array.isArray(recs[key])) {
//               recs[key] = [recs[key]];
//             }
//           });
//           this.recommendationsByCategory = recs;
//         },
//         (error) => {
//           this.recommendationsByCategory = {};
//         }
//       );
//   }

//   getCategoryTitle(key: string): string {
//     switch (key) {
//       case 'new_customer': return 'המלצות ללקוח חדש';
//       case 'similar_last_order': return 'מנות דומות להזמנה האחרונה';
//       case 'similar_to_popular': return 'מנות דומות למנה הפופולרית';
//       default: return key;
//     }
//   }
//   addToCart(product: any) {
//     // product הוא כבר אובייקט מלא מהשרת!
//     this.cartService.addItem({
//     name: product.Name_of_the_dish,
//     price: product.Cost,
//     imgSrc: product.imgSrc || '',
//     quantity: 1
//   });
// }

//   goToMenu(): void {
//     this.router.navigate(['/menu']);
//   }

//   goToRecommendations(): void {
//     this.router.navigate(['/recommendation']);
//   }
// }


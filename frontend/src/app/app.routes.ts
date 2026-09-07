// import { Routes } from '@angular/router';

// import { MenuComponent } from '../component/menu/menu.component';
// import { EnterComponent } from '../component/enter/enter.component';
// import { PayComponent } from '../component/pay/pay.component';
// import { ShoppingCartComponent } from '../component/shopping-cart/shopping-cart.component';
// import { RecommendationComponent } from '../component/recommendation/recommendation.component';

// export const routes: Routes = [
  
//   {path: 'enter', component: EnterComponent },
  
//   {path: 'menu',component:MenuComponent},
//   {path: 'pay', component: PayComponent},
//   {path: 'shopping-cart',component:ShoppingCartComponent},
//   { path: 'recommendations', component: RecommendationComponent }
// ];

import { Routes } from '@angular/router';

import { MenuComponent } from '../component/menu/menu.component';
import { EnterComponent } from '../component/enter/enter.component';
import { PayComponent } from '../component/pay/pay.component';
import { ShoppingCartComponent } from '../component/shopping-cart/shopping-cart.component';
import { RecommendationComponent } from '../component/recommendation/recommendation.component';

export const routes: Routes = [
  { path: '', redirectTo: 'enter', pathMatch: 'full' },
  { path: 'enter', component: EnterComponent },
  { path: 'menu', component: MenuComponent },
  { path: 'pay', component: PayComponent },
  { path: 'shopping-cart', component: ShoppingCartComponent },
  { path: 'recommendations', component: RecommendationComponent }
];
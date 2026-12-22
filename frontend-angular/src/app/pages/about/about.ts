import { Component } from '@angular/core';

import { Header } from '../../components/header/header';
import { MENU_ITEMS } from '../../menu-items';

@Component({
  selector: 'app-about',
  imports: [Header],
  templateUrl: './about.html',
  styleUrl: './about.css',
})
export class About {
  protected readonly menuItems = MENU_ITEMS;
}

import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { RouterTestingHarness } from '@angular/router/testing';

import { routes } from './app.routes';

describe('App routes', () => {
  beforeEach(() => {
    TestBed.configureTestingModule({ providers: [provideRouter(routes)] });
  });

  it('shows the about page', async () => {
    const harness = await RouterTestingHarness.create('/about');
    expect(harness.routeNativeElement?.textContent).toContain('Filtero is an innovative');
  });

  it('shows the 404 page for unknown addresses', async () => {
    const harness = await RouterTestingHarness.create('/does-not-exist');
    expect(harness.routeNativeElement?.textContent).toContain('404 - Not Found');
  });
});

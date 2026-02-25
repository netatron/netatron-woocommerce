import { useState } from 'react';
import { CommandInput } from './components/CommandInput';
import { ActionResult } from './components/ActionResult';
import { ProductList } from './components/ProductList';
import { executeCommand } from './api/client';
import { ActionResponse } from './types/action';

function App() {
  const [result, setResult] = useState<ActionResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [products, setProducts] = useState<ActionResponse['products']>([]);

  const handleExecute = async (command: string) => {
    setIsLoading(true);
    setResult(null);

    try {
      const response = await executeCommand(command);
      setResult(response);

      if (response.success && response.products) {
        setProducts(response.products);
      } else if (response.success && response.action === 'list_products' && response.products) {
        setProducts(response.products);
      } else if (response.success && response.action === 'create_product') {
        if (products.length > 0) {
          const updatedProducts = [...products];
          if (response.product) {
            updatedProducts.unshift(response.product);
          }
          setProducts(updatedProducts);
        }
      } else if (response.success && response.action === 'delete_product' && response.deleted) {
        setProducts(products.filter((p) => p.id !== response.product_id));
      }
    } catch (error) {
      setResult({
        success: false,
        action: 'unknown',
        error: {
          code: 'CLIENT_ERROR',
          message: error instanceof Error ? error.message : 'Unknown error occurred',
        },
      });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-6xl mx-auto px-4 py-8">
        <header className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">WooCommerce Control Panel</h1>
          <p className="mt-2 text-sm text-gray-600">Natural language interface for store management</p>
        </header>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 mb-6">
          <CommandInput onExecute={handleExecute} isLoading={isLoading} />
        </div>

        {result && (
          <div className="mb-6">
            <ActionResult result={result} isLoading={isLoading} />
          </div>
        )}

        {products.length > 0 && (
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Products</h2>
            <ProductList products={products} />
          </div>
        )}
      </div>
    </div>
  );
}

export default App;

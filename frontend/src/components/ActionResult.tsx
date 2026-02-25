import { ActionResponse } from '../types/action';

interface ActionResultProps {
  result: ActionResponse | null;
  isLoading: boolean;
}

export function ActionResult({ result, isLoading }: ActionResultProps) {
  if (isLoading) {
    return (
      <div className="status-loading">
        <div className="flex items-center space-x-2">
          <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600"></div>
          <span className="font-medium">Executing command...</span>
        </div>
      </div>
    );
  }

  if (!result) {
    return null;
  }

  if (result.success) {
    return (
      <div className="status-success">
        <div className="flex items-start space-x-2">
          <svg className="w-5 h-5 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
            <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
          </svg>
          <div className="flex-1">
            <div className="font-medium">Action completed successfully</div>
            {result.action === 'create_product' && result.product && (
              <div className="mt-2 text-sm">
                <div>Product created: <span className="font-mono font-semibold">{result.product.name}</span></div>
                {result.product_id && (
                  <div className="text-gray-600">ID: {result.product_id}</div>
                )}
              </div>
            )}
            {result.action === 'delete_product' && result.deleted && (
              <div className="mt-2 text-sm">
                Product deleted: <span className="font-mono font-semibold">{result.product_id}</span>
              </div>
            )}
            {result.action === 'list_products' && result.products && (
              <div className="mt-2 text-sm">
                Found {result.products.length} product{result.products.length !== 1 ? 's' : ''}
                {result.pagination && (
                  <span className="text-gray-600"> (Total: {result.pagination.total})</span>
                )}
              </div>
            )}
            {result.execution_time_ms && (
              <div className="mt-1 text-xs text-gray-600">
                Execution time: {result.execution_time_ms}ms
              </div>
            )}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="status-error">
      <div className="flex items-start space-x-2">
        <svg className="w-5 h-5 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
          <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
        </svg>
        <div className="flex-1">
          <div className="font-medium">Action failed</div>
          {result.error && (
            <div className="mt-2 text-sm">
              <div className="font-mono">{result.error.code}</div>
              <div className="mt-1">{result.error.message}</div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

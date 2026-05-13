$(document).ready(function() {
    $('.add-to-cart').click(function(e) {
        e.preventDefault();
        var productId = $(this).data('product-id');
        var quantity = $('#quantity').val() || 1;
        
        $.ajax({
            url: '/add-to-cart/' + productId + '/',
            type: 'GET',
            success: function(response) {
                if (response.success) {
                    updateCartCount(response.cart_count);
                    showNotification('Product added to cart!', 'success');
                }
            },
            error: function() {
                showNotification('Error adding product to cart', 'danger');
            }
        });
    });
    
    function updateCartCount(count) {
        $('.badge.bg-danger').text(count);
        if (count === 0) {
            $('.badge.bg-danger').hide();
        } else {
            $('.badge.bg-danger').show();
        }
    }
    
    function showNotification(message, type) {
        var alert = $('<div class="alert alert-' + type + ' alert-dismissible fade show" role="alert">' +
            message +
            '<button type="button" class="btn-close" data-bs-dismiss="alert"></button>' +
            '</div>');
        $('main').prepend(alert);
        setTimeout(function() {
            alert.alert('close');
        }, 3000);
    }
});
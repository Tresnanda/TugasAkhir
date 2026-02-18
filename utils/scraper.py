import streamlit as st
import pandas as pd
import requests
import time


def get_product_id(url):
    headers = {
        'sec-ch-ua-platform': '"Android"',
        'sec-ch-ua': '"Chromium";v="142", "Google Chrome";v="142", "Not_A Brand";v="99"',
        'x-price-center': 'false',
        'sec-ch-ua-mobile': '?1',
        'bd-device-id': '7401469591467623953',
        'x-tkpd-akamai': 'pdpGetLayout',
        'accept': '*/*',
        'content-type': 'application/json',
        'x-date': 'Mon, 09 Feb 2026 00:44:30 +0800',
        'x-version': '3a8a36b',
        'Referer': 'https://www.tokopedia.com/',
        'x-source': 'tokopedia-lite',
        'x-device': 'desktop',
        'User-Agent': 'Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Mobile Safari/537.36',
        'DNT': '1',
        'x-tkpd-lite-service': 'zeus',
    }

    shop_domain = url.split('/')[3]
    product_key = url.split('/')[-1].split('?')[0]

    json_data = [
        {
            'operationName': 'PDPGetLayoutQuery',
            'variables': {
                'shopDomain': f'{shop_domain}',
                'productKey': f'{product_key}',
                'layoutID': '',
                'apiVersion': 1,
                'deviceID': '',
                'extParam': '',
            },
            'query': 'fragment ProductVariant on pdpDataProductVariant {\n  errorCode\n  parentID\n  defaultChild\n  sizeChart\n  totalStockFmt\n  variants {\n    productVariantID\n    variantID\n    name\n    identifier\n    option {\n      picture {\n        urlOriginal: url\n        urlThumbnail: url100\n        __typename\n      }\n      productVariantOptionID\n      variantUnitValueID\n      value\n      hex\n      stock\n      __typename\n    }\n    __typename\n  }\n  children {\n    productID\n    price\n    priceFmt\n    slashPriceFmt\n    discPercentage\n    optionID\n    optionName\n    productName\n    productURL\n    picture {\n      urlOriginal: url\n      urlThumbnail: url100\n      __typename\n    }\n    stock {\n      stock\n      isBuyable\n      stockWordingHTML\n      minimumOrder\n      maximumOrder\n      __typename\n    }\n    isCOD\n    isWishlist\n    campaignInfo {\n      campaignID\n      campaignType\n      campaignTypeName\n      campaignIdentifier\n      background\n      discountPercentage\n      originalPrice\n      discountPrice\n      stock\n      stockSoldPercentage\n      startDate\n      endDate\n      endDateUnix\n      appLinks\n      isAppsOnly\n      isActive\n      hideGimmick\n      isCheckImei\n      minOrder\n      __typename\n    }\n    thematicCampaign {\n      additionalInfo\n      background\n      campaignName\n      icon\n      __typename\n    }\n    __typename\n  }\n  __typename\n}\n\nfragment ProductMedia on pdpDataProductMedia {\n  media {\n    type\n    urlOriginal: URLOriginal\n    urlThumbnail: URLThumbnail\n    urlMaxRes: URLMaxRes\n    videoUrl: videoURLAndroid\n    prefix\n    suffix\n    description\n    variantOptionID\n    __typename\n  }\n  videos {\n    source\n    url\n    __typename\n  }\n  __typename\n}\n\nfragment ProductCategoryCarousel on pdpDataCategoryCarousel {\n  linkText\n  titleCarousel\n  applink\n  list {\n    categoryID\n    icon\n    title\n    isApplink\n    applink\n    __typename\n  }\n  __typename\n}\n\nfragment ProductHighlight on pdpDataProductContent {\n  name\n  price {\n    value\n    currency\n    priceFmt\n    slashPriceFmt\n    discPercentage\n    __typename\n  }\n  campaign {\n    campaignID\n    campaignType\n    campaignTypeName\n    campaignIdentifier\n    background\n    percentageAmount\n    originalPrice\n    discountedPrice\n    originalStock\n    stock\n    stockSoldPercentage\n    threshold\n    startDate\n    endDate\n    endDateUnix\n    appLinks\n    isAppsOnly\n    isActive\n    hideGimmick\n    __typename\n  }\n  thematicCampaign {\n    additionalInfo\n    background\n    campaignName\n    icon\n    __typename\n  }\n  stock {\n    useStock\n    value\n    stockWording\n    __typename\n  }\n  variant {\n    isVariant\n    parentID\n    __typename\n  }\n  wholesale {\n    minQty\n    price {\n      value\n      currency\n      __typename\n    }\n    __typename\n  }\n  isCashback {\n    percentage\n    __typename\n  }\n  isTradeIn\n  isOS\n  isPowerMerchant\n  isWishlist\n  isCOD\n  preorder {\n    duration\n    timeUnit\n    isActive\n    preorderInDays\n    __typename\n  }\n  __typename\n}\n\nfragment ProductCustomInfo on pdpDataCustomInfo {\n  icon\n  title\n  isApplink\n  applink\n  separator\n  description\n  __typename\n}\n\nfragment ProductInfo on pdpDataProductInfo {\n  row\n  content {\n    title\n    subtitle\n    applink\n    __typename\n  }\n  __typename\n}\n\nfragment ProductDetail on pdpDataProductDetail {\n  content {\n    title\n    subtitle\n    applink\n    showAtFront\n    isAnnotation\n    __typename\n  }\n  __typename\n}\n\nfragment ProductDataInfo on pdpDataInfo {\n  icon\n  title\n  isApplink\n  applink\n  content {\n    icon\n    text\n    __typename\n  }\n  __typename\n}\n\nfragment ProductSocial on pdpDataSocialProof {\n  row\n  content {\n    icon\n    title\n    subtitle\n    applink\n    type\n    rating\n    __typename\n  }\n  __typename\n}\n\nfragment ProductDetailMediaComponent on pdpDataProductDetailMediaComponent {\n  title\n  description\n  contentMedia {\n    url\n    ratio\n    type\n    __typename\n  }\n  show\n  ctaText\n  __typename\n}\n\nquery PDPGetLayoutQuery($shopDomain: String, $productKey: String, $layoutID: String, $apiVersion: Float, $userLocation: pdpUserLocation, $extParam: String, $tokonow: pdpTokoNow, $deviceID: String) {\n  pdpGetLayout(shopDomain: $shopDomain, productKey: $productKey, layoutID: $layoutID, apiVersion: $apiVersion, userLocation: $userLocation, extParam: $extParam, tokonow: $tokonow, deviceID: $deviceID) {\n    requestID\n    name\n    pdpSession\n    basicInfo {\n      alias\n      createdAt\n      isQA\n      id: productID\n      shopID\n      shopName\n      minOrder\n      maxOrder\n      weight\n      weightUnit\n      condition\n      status\n      url\n      needPrescription\n      catalogID\n      isLeasing\n      isBlacklisted\n      isTokoNow\n      menu {\n        id\n        name\n        url\n        __typename\n      }\n      category {\n        id\n        name\n        title\n        breadcrumbURL\n        isAdult\n        isKyc\n        minAge\n        detail {\n          id\n          name\n          breadcrumbURL\n          isAdult\n          __typename\n        }\n        __typename\n      }\n      txStats {\n        transactionSuccess\n        transactionReject\n        countSold\n        paymentVerified\n        itemSoldFmt\n        __typename\n      }\n      stats {\n        countView\n        countReview\n        countTalk\n        rating\n        __typename\n      }\n      __typename\n    }\n    components {\n      name\n      type\n      position\n      data {\n        ...ProductMedia\n        ...ProductHighlight\n        ...ProductInfo\n        ...ProductDetail\n        ...ProductSocial\n        ...ProductDataInfo\n        ...ProductCustomInfo\n        ...ProductVariant\n        ...ProductCategoryCarousel\n        ...ProductDetailMediaComponent\n        __typename\n      }\n      __typename\n    }\n    __typename\n  }\n}\n',
        },
    ]

    response = requests.post('https://gql.tokopedia.com/graphql/PDPGetLayoutQuery', 
                           headers=headers, json=json_data)
    response_data = response.json()

    product_id = response_data[0]['data']['pdpGetLayout']['basicInfo']['id']
    return product_id


def fetch_reviews_page(product_id, page_number, url):
    headers = {
        'x-tkpd-pdpb': '0',
        'sec-ch-ua-platform': '"Android"',
        'x-version': '0cbc4a6',
        'Referer': 'https://www.tokopedia.com/',
        'sec-ch-ua': '"Not(A:Brand";v="8", "Chromium";v="144", "Google Chrome";v="144"',
        'x-price-center': 'false',
        'sec-ch-ua-mobile': '?1',
        'bd-device-id': '7401469591467623953',
        'x-source': 'tokopedia-lite',
        'x-device': 'desktop',
        'User-Agent': 'Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Mobile Safari/537.36',
        'accept': '*/*',
        'DNT': '1',
        'content-type': 'application/json',
        'x-tkpd-lite-service': 'zeus',
    }
    
    json_data = [
        {
            'operationName': 'productReviewList',
            'variables': {
                'productID': f'{product_id}',
                'page': page_number,
                'limit': 10,
                'sortBy': 'create_time desc',
                'filterBy': '',
            },
            'query': 'query productReviewList($productID: String!, $page: Int!, $limit: Int!, $sortBy: String, $filterBy: String) {\n  productrevGetProductReviewList(productID: $productID, page: $page, limit: $limit, sortBy: $sortBy, filterBy: $filterBy) {\n    productID\n    list {\n      id: feedbackID\n      variantName\n      message\n      productRating\n      reviewCreateTime\n      reviewCreateTimestamp\n      isReportable\n      isAnonymous\n      imageAttachments {\n        attachmentID\n        imageThumbnailUrl\n        imageUrl\n        __typename\n      }\n      videoAttachments {\n        attachmentID\n        videoUrl\n        __typename\n      }\n      reviewResponse {\n        message\n        createTime\n        __typename\n      }\n      user {\n        userID\n        fullName\n        image\n        url\n        __typename\n      }\n      likeDislike {\n        totalLike\n        likeStatus\n        __typename\n      }\n      stats {\n        key\n        formatted\n        count\n        __typename\n      }\n      badRatingReasonFmt\n      __typename\n    }\n    shop {\n      shopID\n      name\n      url\n      image\n      __typename\n    }\n    hasNext\n    totalReviews\n    __typename\n  }\n}\n',
        },
    ]

    try:
        response = requests.post('https://gql.tokopedia.com/graphql/productReviewList', 
                               headers=headers, json=json_data)
        data = response.json()
        status = data[0]['data']['productrevGetProductReviewList']
        if status is None:
            return None
        return status['list']
    except Exception as e:
        print(f"Error fetching reviews on page {page_number}: {e}")
        return None


def scrape_reviews(url, status_container):
    status_container.write("🔍 Finding Product ID...")
    product_id = get_product_id(url)
    
    if not product_id:
        status_container.error("Could not find Product ID.")
        return pd.DataFrame()

    status_container.write(f"✅ Product ID: {product_id}. Starting extraction...")

    all_reviews = []
    page_number = 1

    progress_bar = st.progress(0)
    
    while True:
        status_container.write(f"📄 Scraping Page {page_number}...")
        
        reviews = fetch_reviews_page(product_id, page_number, url)

        if not reviews or len(reviews) == 0:
            break
            
        all_reviews.extend(reviews)
        page_number += 1
        
        time.sleep(0.5)
    
    progress_bar.progress(100)
    status_container.success(f"🎉 Finished! Extracted {len(all_reviews)} reviews from {page_number-1} pages.")
    
    review_messages = []
    product_ratings = []
    
    for review in all_reviews:
        if review['message']:
            review_text = str(review['message'])
            review_text = review_text.strip()
            review_text = review_text.replace('\n', ' ')
            review_text = review_text.replace('"', '')
            review_messages.append(review_text)
            product_ratings.append(review['productRating'])

    df = pd.DataFrame({
        'Review Message': review_messages, 
        'Product Rating': product_ratings
    })
    return df
